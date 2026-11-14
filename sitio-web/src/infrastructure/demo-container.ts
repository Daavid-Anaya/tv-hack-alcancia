import type { ChangeStrategyDeps } from "@/application/change-strategy";
import type { ContributeDeps } from "@/application/contribute";
import type { RegistrationDeps } from "@/application/registration";
import { processScheduledCharges, type ScheduledSavingDeps } from "@/application/scheduled-saving";
import type { SendMoneyDeps } from "@/application/send-money";
import type { WalletDeps } from "@/application/wallet";
import type { WhatsAppDeps } from "@/application/whatsapp";
import { settleWithdrawals, type WithdrawDeps } from "@/application/withdraw";
import { DemoClock } from "./demo-clock";
import { LocalStorageAccountRepository, type KeyValueStorage } from "./local-storage-account-repository";
import { LocalStorageReceiverRepository } from "./local-storage-receiver-repository";
import { SimulatedKyc } from "./simulated-kyc";
import { SimulatedOtp } from "./simulated-otp";
import { SimulatedPaymentGateway } from "./simulated-payment-gateway";
import { SimulatedPricing } from "./simulated-pricing";
import { StaticStrategyResults } from "./static-strategy-results";

/** Switches the presenter can flip during the demo. */
export interface DemoSettings {
  /** Makes the next identity check fail once, to show the retry path of F1. */
  rejectNextIdentityCheck: boolean;
}

export interface DemoServices
  extends
    RegistrationDeps,
    SendMoneyDeps,
    WhatsAppDeps,
    ContributeDeps,
    WithdrawDeps,
    WalletDeps,
    ChangeStrategyDeps,
    ScheduledSavingDeps {
  readonly settings: DemoSettings;
  /** The same clock as `clock`, with the presenter's controls. */
  readonly demoClock: DemoClock;
}

const SIMULATED_KYC_DELAY_MS = 900;

function memoryStorage(): KeyValueStorage {
  const data = new Map<string, string>();
  return {
    getItem: (key) => data.get(key) ?? null,
    setItem: (key, value) => void data.set(key, value),
    removeItem: (key) => void data.delete(key),
  };
}

/** localStorage can be blocked (private mode); the demo still works in memory. */
function browserStorage(): KeyValueStorage {
  try {
    const storage = window.localStorage;
    const probe = "alcancia-demo:probe";
    storage.setItem(probe, probe);
    storage.removeItem(probe);
    return storage;
  } catch {
    return memoryStorage();
  }
}

let services: DemoServices | null = null;

/** Composition root of the demo. Call it only from client components. */
export function getDemoServices(): DemoServices {
  if (services) return services;

  const settings: DemoSettings = { rejectNextIdentityCheck: false };
  const storage = browserStorage();
  const demoClock = new DemoClock(storage);
  services = {
    settings,
    demoClock,
    otp: new SimulatedOtp(),
    kyc: new SimulatedKyc({
      delayMs: SIMULATED_KYC_DELAY_MS,
      shouldReject: () => {
        const reject = settings.rejectNextIdentityCheck;
        settings.rejectNextIdentityCheck = false;
        return reject;
      },
    }),
    accounts: new LocalStorageAccountRepository(storage),
    receivers: new LocalStorageReceiverRepository(storage),
    pricing: new SimulatedPricing(),
    strategyResults: new StaticStrategyResults(),
    payments: new SimulatedPaymentGateway(),
    clock: demoClock,
    ids: { next: () => crypto.randomUUID() },
  };
  return services;
}

/** "Reiniciar demo": forgets every account, card and chat of the demo. */
export async function resetDemo(): Promise<void> {
  const { accounts, receivers, demoClock } = getDemoServices();
  demoClock.reset();
  await Promise.all([accounts.clear(), receivers.clear()]);
}

/** Everything the clock makes due: long-term withdrawals after their wait (RN-16) and scheduled charges (F9). */
export async function settleDueOperations(): Promise<void> {
  const demo = getDemoServices();
  await settleWithdrawals(demo);
  await processScheduledCharges(demo);
}

/** "Adelantar días (demo)": moves the demo clock and processes whatever became due. */
export async function advanceDemoDays(days: number): Promise<void> {
  getDemoServices().demoClock.advanceDays(days);
  await settleDueOperations();
}

/** "Adelantar al próximo cargo (demo)": jumps to the day of the next scheduled charge (F9). */
export async function advanceToNextCharge(nextChargeAt: string): Promise<void> {
  const { demoClock } = getDemoServices();
  const days = Math.ceil((new Date(nextChargeAt).getTime() - demoClock.now().getTime()) / 86_400_000);
  await advanceDemoDays(Math.max(days, 0));
}
