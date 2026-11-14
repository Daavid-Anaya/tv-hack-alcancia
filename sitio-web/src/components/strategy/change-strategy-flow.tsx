"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { panelVariants } from "@/components/panel";
import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  STRATEGY_CHANGE_CHECK,
  StrategyChangeVerificationError,
  confirmStrategyChange,
  loadStrategyChoices,
  sendStrategyChangeCode,
  type StrategyChangeCheck,
  type StrategyChoices,
} from "@/application/change-strategy";
import type { OtpChallenge } from "@/application/ports/otp-port";
import { NoAccountError } from "@/application/send-money";
import { getStrategy, type StrategyId } from "@/domain/strategy";
import { DECISION_CHANNEL, type StrategyChange } from "@/domain/strategy-change";
import { getDemoServices } from "@/infrastructure/demo-container";
import { formatDateTime, formatPercent, maskPhone } from "@/lib/format";
import { RISK_LEVEL_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";
import { HypotheticalResultsNote, SampleDataBadge } from "./hypothetical-results-note";

type LoadState =
  | { readonly status: "loading" }
  | { readonly status: "no-account" }
  | { readonly status: "ready"; readonly choices: StrategyChoices };

type Flow =
  | { readonly step: "choose" }
  | { readonly step: "confirm"; readonly to: StrategyId; readonly challenge: OtpChallenge | null }
  | { readonly step: "done"; readonly change: StrategyChange };

const CHECK_MESSAGE: Record<StrategyChangeCheck, string> = {
  [STRATEGY_CHANGE_CHECK.SAME_STRATEGY]: "Ya tienes esa estrategia. Elige otra para cambiarla.",
  [STRATEGY_CHANGE_CHECK.PROFILE_CONFIRMATION]: "Marca la casilla para confirmar que es tu decisión.",
  [STRATEGY_CHANGE_CHECK.CODE]: "El código no es correcto. Revísalo o pide otro.",
};

const CHANNEL_LABEL = {
  [DECISION_CHANNEL.WEB]: "desde la web",
  [DECISION_CHANNEL.WHATSAPP]: "por WhatsApp",
} as const;

async function loadState(): Promise<LoadState> {
  try {
    return { status: "ready", choices: await loadStrategyChoices(getDemoServices()) };
  } catch (cause) {
    if (cause instanceof NoAccountError) return { status: "no-account" };
    throw cause;
  }
}

function strategyLabel(id: StrategyId): string {
  const strategy = getStrategy(id);
  return `${strategy.name} · ${strategy.subtitle}`;
}

/** F7 on the web: compare the three strategies, choose one, confirm the express decision and the SMS code. */
export function ChangeStrategyFlow() {
  const [load, setLoad] = useState<LoadState>({ status: "loading" });
  const [flow, setFlow] = useState<Flow>({ step: "choose" });
  const [selected, setSelected] = useState<StrategyId | null>(null);
  const [ownDecision, setOwnDecision] = useState(false);
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isWorking, setIsWorking] = useState(false);

  const reload = useCallback(async () => {
    const next = await loadState();
    setLoad(next);
    if (next.status === "ready") setSelected(next.choices.currentId);
  }, []);

  useEffect(() => {
    let active = true;
    void loadState().then((next) => {
      if (!active) return;
      setLoad(next);
      if (next.status === "ready") setSelected(next.choices.currentId);
    });
    return () => {
      active = false;
    };
  }, []);

  if (load.status === "loading") {
    return <p className="text-muted-foreground">Cargando…</p>;
  }
  if (load.status === "no-account") {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Primero abre tu cuenta</h1>
        <Link href="/registro" className={buttonVariants()}>
          Empezar a ahorrar
        </Link>
      </div>
    );
  }

  const { choices } = load;
  const current = getStrategy(choices.currentId);
  const profileStrategy = getStrategy(choices.profile.strategyId);
  const profileLevel = RISK_LEVEL_LABEL[choices.profile.level].toLowerCase();
  const sample = choices.options.find((option) => option.results.isSample)?.results;

  const run = async (action: () => Promise<void>) => {
    setError(null);
    setIsWorking(true);
    try {
      await action();
    } catch (cause) {
      if (cause instanceof StrategyChangeVerificationError) setError(CHECK_MESSAGE[cause.check]);
      else throw cause;
    } finally {
      setIsWorking(false);
    }
  };

  const sendCode = (to: StrategyId) =>
    run(async () => {
      const challenge = await sendStrategyChangeCode(getDemoServices());
      setCode("");
      setFlow({ step: "confirm", to, challenge });
    });

  const confirm = (to: StrategyId) =>
    run(async () => {
      const change = await confirmStrategyChange(getDemoServices(), {
        to,
        outsideProfileConfirmed: ownDecision,
        code,
      });
      setFlow({ step: "done", change });
      await reload();
    });

  const restart = () => {
    setFlow({ step: "choose" });
    setOwnDecision(false);
    setCode("");
    setError(null);
  };

  return (
    <div className="flex flex-col gap-6">
      {flow.step === "choose" ? (
        <>
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">Mi estrategia</h1>
            <p className="text-muted-foreground">
              Hoy tu dinero de largo plazo sigue <strong className="text-foreground">{current.name}</strong>. Tu perfil
              de riesgo es {profileLevel} y le corresponde{" "}
              <strong className="text-foreground">{profileStrategy.name}</strong>.
            </p>
          </div>

          <fieldset className="flex flex-col gap-3">
            <legend className="mb-3 font-medium">Compara las tres estrategias</legend>
            {sample ? <SampleDataBadge results={sample} className="mb-1" /> : null}
            {choices.options.map(({ strategy, results }) => {
              const isCurrent = strategy.id === choices.currentId;
              const isProfile = strategy.id === choices.profile.strategyId;
              return (
                <ChoiceCard
                  key={strategy.id}
                  name="strategy"
                  value={strategy.id}
                  checked={selected === strategy.id}
                  onChange={() => setSelected(strategy.id)}
                  title={
                    <span className="flex flex-wrap items-center gap-x-2 gap-y-1">
                      {strategy.name}
                      <span className="font-normal text-muted-foreground">· {strategy.subtitle}</span>
                      {isProfile ? (
                        <span className="rounded-full bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary">
                          Tu perfil
                        </span>
                      ) : null}
                      {isCurrent ? (
                        <span className="rounded-full border border-border px-2 py-0.5 text-xs font-medium">
                          Actual
                        </span>
                      ) : null}
                    </span>
                  }
                  hint={
                    <span className="flex flex-col gap-1.5">
                      <span>Riesgo {RISK_LEVEL_LABEL[strategy.riskLevel].toLowerCase()}</span>
                      <span className="grid grid-cols-2 gap-2 text-foreground">
                        <span className="flex flex-col">
                          <span className="text-xs text-muted-foreground">Ganancia anual</span>
                          <span className="font-medium tabular-nums">
                            {formatPercent(results.cagr, { signed: true })}
                          </span>
                        </span>
                        <span className="flex flex-col">
                          <span className="text-xs text-muted-foreground">Peor caída</span>
                          <span className="font-medium tabular-nums text-destructive">
                            {formatPercent(results.maxDrawdown)}
                          </span>
                        </span>
                      </span>
                    </span>
                  }
                />
              );
            })}
          </fieldset>
          <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
            {choices.options.map(({ strategy }) => (
              <Link
                key={strategy.id}
                href={`/estrategias/${strategy.id}`}
                className="font-medium text-primary underline-offset-4 hover:underline"
              >
                Resultados de {strategy.name}
              </Link>
            ))}
          </div>
          {sample ? <HypotheticalResultsNote results={sample} /> : null}

          <Button
            onClick={() => selected && void sendCode(selected)}
            disabled={!selected || selected === choices.currentId || isWorking}
          >
            {!selected || selected === choices.currentId
              ? "Elige otra estrategia para cambiarla"
              : `Cambiar a ${getStrategy(selected).name}`}
          </Button>

          {choices.history.length > 0 ? (
            <section className="flex flex-col gap-2" aria-labelledby="history-title">
              <h2 id="history-title" className="font-medium">
                Tus cambios
              </h2>
              <ul className="flex flex-col divide-y divide-border text-sm">
                {[...choices.history].reverse().map((change) => (
                  <li key={change.id} className="flex flex-col gap-0.5 py-2">
                    <span>
                      De {getStrategy(change.from).name} a <strong>{getStrategy(change.to).name}</strong>
                      {change.outsideProfile ? " · por decisión propia, fuera de tu perfil" : ""}
                    </span>
                    <span className="text-muted-foreground">
                      {formatDateTime(change.decidedAt)} · {CHANNEL_LABEL[change.channel]}
                    </span>
                  </li>
                ))}
              </ul>
            </section>
          ) : null}
        </>
      ) : null}

      {flow.step === "confirm" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">Confirma el cambio</h1>
            <p className="text-muted-foreground">
              De {strategyLabel(choices.currentId)} a{" "}
              <strong className="text-foreground">{strategyLabel(flow.to)}</strong>.
            </p>
          </div>

          {flow.to !== choices.profile.strategyId ? (
            <div className={cn(panelVariants({ tone: "highlight" }), "flex flex-col gap-3")}>
              <p className="text-sm">
                Por tu perfil de riesgo {profileLevel} te corresponde{" "}
                <strong>{strategyLabel(profileStrategy.id)}</strong>. {getStrategy(flow.to).name} es de riesgo{" "}
                {RISK_LEVEL_LABEL[getStrategy(flow.to).riskLevel].toLowerCase()}.
              </p>
              <label className="flex items-start gap-3 text-sm">
                <input
                  type="checkbox"
                  className="mt-0.5 size-5 shrink-0 accent-primary"
                  checked={ownDecision}
                  onChange={(event) => setOwnDecision(event.target.checked)}
                />
                <span>
                  Elijo {getStrategy(flow.to).name} por decisión propia, aunque no es la que corresponde a mi perfil.
                </span>
              </label>
            </div>
          ) : null}

          {flow.challenge?.demoCode ? (
            <p className={cn(panelVariants({ tone: "subtle" }), "text-sm")}>
              Modo demo: el SMS no se envía. Tu código es{" "}
              <strong className="font-mono text-base">{flow.challenge.demoCode}</strong>
            </p>
          ) : null}
          <div className="flex flex-col gap-2">
            <Label htmlFor="strategyCode">Código de 6 números</Label>
            <p className="text-sm text-muted-foreground">
              Te lo mandamos por SMS al {maskPhone(flow.challenge?.phone ?? "")}.
            </p>
            <Input
              id="strategyCode"
              inputMode="numeric"
              autoComplete="one-time-code"
              maxLength={6}
              value={code}
              onChange={(event) => setCode(event.target.value)}
            />
          </div>
          <div className="flex flex-col gap-2">
            <Button onClick={() => void confirm(flow.to)} disabled={isWorking}>
              {isWorking ? "Confirmando…" : `Confirmar el cambio a ${getStrategy(flow.to).name}`}
            </Button>
            <Button variant="ghost" onClick={() => void sendCode(flow.to)} disabled={isWorking}>
              Mandarme otro código
            </Button>
            <Button variant="ghost" onClick={restart}>
              Volver a comparar
            </Button>
          </div>
        </div>
      ) : null}

      {flow.step === "done" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2" role="status">
            <p className="text-4xl" aria-hidden>
              ✓
            </p>
            <h1 className="text-2xl font-normal tracking-tight">
              Listo, tu estrategia ahora es {getStrategy(flow.change.to).name}
            </h1>
            <p className="text-muted-foreground">
              Registramos tu decisión el {formatDateTime(flow.change.decidedAt)} {CHANNEL_LABEL[flow.change.channel]}.
              {flow.change.outsideProfile ? " Quedó anotado que la elegiste por decisión propia." : ""}
            </p>
          </div>
          <div className="flex flex-col gap-2">
            <Link href="/cartera" className={buttonVariants()}>
              Ver mi cartera
            </Link>
            <Button variant="ghost" onClick={restart}>
              Ver mis estrategias
            </Button>
          </div>
        </div>
      ) : null}

      {error ? (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      ) : null}
    </div>
  );
}
