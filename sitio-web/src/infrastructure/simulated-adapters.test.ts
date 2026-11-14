import { describe, expect, it } from "vitest";
import { KYC_REJECTION_REASON, KYC_STATUS } from "@/application/ports/kyc-port";
import { openAccount } from "@/domain/account";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { RISK_LEVEL } from "@/domain/strategy";
import { LocalStorageAccountRepository, type KeyValueStorage } from "./local-storage-account-repository";
import { usd } from "@/domain/money";
import { createReceiver } from "@/domain/receiver";
import { LocalStorageReceiverRepository } from "./local-storage-receiver-repository";
import { PAYMENT_METHOD } from "@/domain/deposit";
import { mxn } from "@/domain/money";
import { SimulatedKyc } from "./simulated-kyc";
import { SimulatedPaymentGateway } from "./simulated-payment-gateway";
import { SimulatedPricing } from "./simulated-pricing";
import { SimulatedOtp } from "./simulated-otp";
import { DemoClock } from "./demo-clock";

const at = "2026-11-13T12:00:00.000Z";

function memoryStorage(): KeyValueStorage & { data: Map<string, string> } {
  const data = new Map<string, string>();
  return {
    data,
    getItem: (key) => data.get(key) ?? null,
    setItem: (key, value) => void data.set(key, value),
    removeItem: (key) => void data.delete(key),
  };
}

const account = openAccount({
  id: "a1",
  phone: "+12135550199",
  identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: at },
  riskProfile: { score: 6, level: RISK_LEVEL.LOW },
  scheduledSaving: null,
  recipients: [],
  createdAt: at,
});

describe("SimulatedOtp", () => {
  it("shows the code in the demo and accepts it only once", async () => {
    const otp = new SimulatedOtp(() => "654321");

    expect(await otp.send("+1")).toEqual({ phone: "+1", demoCode: "654321" });
    expect(await otp.verify("+1", "111111")).toBe(false);
    expect(await otp.verify("+1", "654321")).toBe(true);
    expect(await otp.verify("+1", "654321")).toBe(false);
  });

  it("generates 6-digit codes by default", async () => {
    const { demoCode } = await new SimulatedOtp().send("+1");

    expect(demoCode).toMatch(/^\d{6}$/);
  });
});

describe("SimulatedKyc", () => {
  const request = {
    documentType: IDENTITY_DOCUMENT.INE,
    fullName: "Juan Pérez",
    documentImage: "ine.jpg",
    selfie: "selfie.jpg",
  };

  it("approves a document with its selfie", async () => {
    expect(await new SimulatedKyc().verify(request)).toEqual({ status: KYC_STATUS.APPROVED, reason: null });
  });

  it("rejects when the selfie is missing", async () => {
    expect(await new SimulatedKyc().verify({ ...request, selfie: "" })).toEqual({
      status: KYC_STATUS.REJECTED,
      reason: KYC_REJECTION_REASON.MISSING_SELFIE,
    });
  });

  it("can simulate an unreadable document to demo the retry path", async () => {
    expect(await new SimulatedKyc({ shouldReject: () => true }).verify(request)).toEqual({
      status: KYC_STATUS.REJECTED,
      reason: KYC_REJECTION_REASON.UNREADABLE_DOCUMENT,
    });
  });
});

describe("LocalStorageAccountRepository", () => {
  it("saves, loads and clears the demo account", async () => {
    const repository = new LocalStorageAccountRepository(memoryStorage());

    expect(await repository.load()).toBeNull();
    await repository.save(account);
    expect(await repository.load()).toEqual(account);
    await repository.clear();
    expect(await repository.load()).toBeNull();
  });

  it("treats corrupted or foreign data as no account", async () => {
    const storage = memoryStorage();
    const repository = new LocalStorageAccountRepository(storage);

    storage.setItem(LocalStorageAccountRepository.KEY, "{not json");
    expect(await repository.load()).toBeNull();

    storage.setItem(LocalStorageAccountRepository.KEY, JSON.stringify({ version: 999, account }));
    expect(await repository.load()).toBeNull();
  });

  it("upgrades accounts saved before transfers existed (version 1)", async () => {
    const storage = memoryStorage();
    const versionOneAccount: Record<string, unknown> = { ...account };
    delete versionOneAccount.remittances;
    storage.setItem(LocalStorageAccountRepository.KEY, JSON.stringify({ version: 1, account: versionOneAccount }));

    expect(await new LocalStorageAccountRepository(storage).load()).toEqual({
      ...versionOneAccount,
      identity: { ...account.identity, holderName: "" },
      remittances: [],
    });
  });

  it("upgrades accounts saved before the holder name existed (version 2)", async () => {
    const storage = memoryStorage();
    const { holderName: _unused, ...identityWithoutName } = account.identity;
    void _unused;
    storage.setItem(
      LocalStorageAccountRepository.KEY,
      JSON.stringify({ version: 2, account: { ...account, identity: identityWithoutName } }),
    );

    expect(await new LocalStorageAccountRepository(storage).load()).toEqual({
      ...account,
      identity: { ...account.identity, holderName: "" },
    });
  });

  it("upgrades accounts saved before withdrawals existed (version 3)", async () => {
    const storage = memoryStorage();
    const versionThreeAccount: Record<string, unknown> = { ...account };
    delete versionThreeAccount.withdrawals;
    storage.setItem(LocalStorageAccountRepository.KEY, JSON.stringify({ version: 3, account: versionThreeAccount }));

    expect(await new LocalStorageAccountRepository(storage).load()).toEqual({ ...account, withdrawals: [] });
  });

  it("upgrades accounts saved before strategy changes were recorded (version 4)", async () => {
    const storage = memoryStorage();
    const versionFourAccount: Record<string, unknown> = { ...account };
    delete versionFourAccount.strategyChanges;
    storage.setItem(LocalStorageAccountRepository.KEY, JSON.stringify({ version: 4, account: versionFourAccount }));

    expect(await new LocalStorageAccountRepository(storage).load()).toEqual({ ...account, strategyChanges: [] });
  });

  it("gives a scheduled saving saved before charge dates existed its next charge (version 5)", async () => {
    const storage = memoryStorage();
    const oldSaving = {
      amount: { cents: 2_500, currency: "USD" },
      frequency: "biweekly",
      chargeAccount: "Tarjeta terminación 4242",
      authorizedAt: "2026-11-13T12:00:00.000Z",
      status: "active",
    };
    storage.setItem(
      LocalStorageAccountRepository.KEY,
      JSON.stringify({ version: 5, account: { ...account, scheduledSaving: oldSaving } }),
    );

    expect((await new LocalStorageAccountRepository(storage).load())?.scheduledSaving).toEqual({
      ...oldSaving,
      destination: { kind: "own_wallet" },
      nextChargeAt: "2026-11-27T12:00:00.000Z",
      charges: [],
    });
  });

  it("sends to the own wallet a scheduled saving saved before family wallets existed (version 6)", async () => {
    const storage = memoryStorage();
    const oldCharge = {
      id: "c1",
      amount: { cents: 2_500, currency: "USD" },
      chargedAt: "2026-11-27T12:00:00.000Z",
      emergency: { cents: 750, currency: "USD" },
      longTerm: { cents: 1_750, currency: "USD" },
    };
    const oldSaving = {
      amount: { cents: 2_500, currency: "USD" },
      frequency: "biweekly",
      chargeAccount: "Tarjeta terminación 4242",
      authorizedAt: "2026-11-13T12:00:00.000Z",
      status: "active",
      nextChargeAt: "2026-12-11T12:00:00.000Z",
      charges: [oldCharge],
    };
    storage.setItem(
      LocalStorageAccountRepository.KEY,
      JSON.stringify({ version: 6, account: { ...account, scheduledSaving: oldSaving } }),
    );

    expect((await new LocalStorageAccountRepository(storage).load())?.scheduledSaving).toEqual({
      ...oldSaving,
      destination: { kind: "own_wallet" },
      charges: [{ ...oldCharge, familyWallet: null }],
    });
  });
});

describe("DemoClock", () => {
  const realNow = () => new Date("2026-11-13T12:00:00.000Z");

  it("tells the real time until the presenter moves it forward", () => {
    const clock = new DemoClock(memoryStorage(), realNow);
    expect(clock.now().toISOString()).toBe("2026-11-13T12:00:00.000Z");

    clock.advanceDays(10);
    expect(clock.now().toISOString()).toBe("2026-11-23T12:00:00.000Z");
  });

  it("keeps the jump after a reload and forgets it on reset", () => {
    const storage = memoryStorage();
    new DemoClock(storage, realNow).advanceDays(2);
    const reloaded = new DemoClock(storage, realNow);
    expect(reloaded.now().toISOString()).toBe("2026-11-15T12:00:00.000Z");

    reloaded.reset();
    expect(new DemoClock(storage, realNow).now().toISOString()).toBe("2026-11-13T12:00:00.000Z");
  });

  it("ignores a corrupted offset", () => {
    const storage = memoryStorage();
    storage.setItem(DemoClock.KEY, "not a number");
    expect(new DemoClock(storage, realNow).now().toISOString()).toBe("2026-11-13T12:00:00.000Z");
  });
});

describe("LocalStorageReceiverRepository", () => {
  const state = {
    receiver: createReceiver({ phone: "+522221234567", name: "María López" }),
    conversation: [],
    pending: null,
  };

  it("keeps each receiver by phone and clears them all", async () => {
    const repository = new LocalStorageReceiverRepository(memoryStorage());

    expect(await repository.load("+522221234567")).toBeNull();
    await repository.save(state);
    expect(await repository.load("+522221234567")).toEqual(state);
    await repository.clear();
    expect(await repository.load("+522221234567")).toBeNull();
  });

  it("gives receivers saved before contributors existed an empty list (version 1)", async () => {
    const storage = memoryStorage();
    const { contributors: _unused, ...oldReceiver } = state.receiver;
    void _unused;
    storage.setItem(
      LocalStorageReceiverRepository.KEY,
      JSON.stringify({ version: 1, byPhone: { "+522221234567": { ...state, receiver: oldReceiver } } }),
    );

    expect(await new LocalStorageReceiverRepository(storage).load("+522221234567")).toEqual(state);
  });

  it("treats corrupted data as empty", async () => {
    const storage = memoryStorage();
    storage.setItem(LocalStorageReceiverRepository.KEY, "{oops");

    expect(await new LocalStorageReceiverRepository(storage).load("+522221234567")).toBeNull();
  });
});

describe("SimulatedPricing", () => {
  it("returns the demo fee and rates", async () => {
    expect(await new SimulatedPricing().current()).toEqual({
      sendFee: usd(299),
      appliedRate: 17.95,
      referenceRate: 18.2,
    });
    expect(await new SimulatedPricing().contributionRates()).toEqual({ appliedRate: 18.45, referenceRate: 18.2 });
  });
});

describe("SimulatedPaymentGateway", () => {
  const gateway = new SimulatedPaymentGateway(() => "123456789012");

  it("charges the OXXO deposit fee only for cash", async () => {
    expect(await gateway.fee(PAYMENT_METHOD.OXXO_CASH)).toEqual(mxn(1_200));
    expect(await gateway.fee(PAYMENT_METHOD.TRANSFER)).toEqual(mxn(0));
    expect(await gateway.fee(PAYMENT_METHOD.DEBIT_CARD)).toEqual(mxn(0));
  });

  it("gives a 14-digit OXXO code, a personal 18-digit CLABE and no reference for cards", async () => {
    const oxxo = await gateway.instructions(PAYMENT_METHOD.OXXO_CASH, "account-1");
    const clabe = await gateway.instructions(PAYMENT_METHOD.TRANSFER, "account-1");

    expect(oxxo).toEqual({ method: PAYMENT_METHOD.OXXO_CASH, reference: "93123456789012" });
    expect(clabe.reference).toMatch(/^\d{18}$/);
    expect(await gateway.instructions(PAYMENT_METHOD.TRANSFER, "account-1")).toEqual(clabe);
    expect((await gateway.instructions(PAYMENT_METHOD.TRANSFER, "account-2")).reference).not.toBe(clabe.reference);
    expect(await gateway.instructions(PAYMENT_METHOD.DEBIT_CARD, "account-1")).toEqual({
      method: PAYMENT_METHOD.DEBIT_CARD,
      reference: null,
    });
  });
});
