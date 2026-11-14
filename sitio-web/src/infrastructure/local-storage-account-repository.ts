import type { AccountRepository } from "@/application/ports/account-repository";
import type { Account } from "@/domain/account";
import { SAVING_DESTINATION, nextChargeDate, type SavingFrequency } from "@/domain/scheduled-saving";

/** The subset of the Web Storage API this adapter needs. */
export interface KeyValueStorage {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}

interface StoredAccount {
  readonly version: number;
  readonly account: Account;
}

const STORAGE_VERSION = 7;

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

/** Each step upgrades an account saved with that version to the next one. */
const UPGRADES: Record<number, (account: Record<string, unknown>) => Record<string, unknown>> = {
  // Version 1 was saved before transfers (F2) existed.
  1: (account) => ({ ...account, remittances: [] }),
  // Version 2 was saved before the identity kept the holder's name (F3 notice).
  2: (account) => ({
    ...account,
    identity: { ...(isRecord(account.identity) ? account.identity : {}), holderName: "" },
  }),
  // Version 3 was saved before withdrawals (F8) existed.
  3: (account) => ({ ...account, withdrawals: [] }),
  // Version 4 was saved before strategy changes (F7) were recorded.
  4: (account) => ({ ...account, strategyChanges: [] }),
  // Version 5 kept the scheduled saving without its charge dates (F9).
  5: (account) => {
    const saving = account.scheduledSaving;
    if (!isRecord(saving)) return account;
    const frequency = saving.frequency as SavingFrequency;
    return {
      ...account,
      scheduledSaving: { ...saving, nextChargeAt: nextChargeDate(String(saving.authorizedAt), frequency), charges: [] },
    };
  },
  // Version 6 was saved before a scheduled saving could go to a family wallet (F10 step 4).
  6: (account) => {
    const saving = account.scheduledSaving;
    if (!isRecord(saving)) return account;
    const charges = Array.isArray(saving.charges) ? saving.charges : [];
    return {
      ...account,
      scheduledSaving: {
        ...saving,
        destination: { kind: SAVING_DESTINATION.OWN_WALLET },
        charges: charges.map((charge) => (isRecord(charge) ? { ...charge, familyWallet: null } : charge)),
      },
    };
  },
};

function readAccount(value: unknown): Account | null {
  if (!isRecord(value) || typeof value.version !== "number" || !isRecord(value.account)) return null;
  let { version } = value;
  let account = value.account;
  while (version < STORAGE_VERSION) {
    const upgrade = UPGRADES[version];
    if (!upgrade) return null;
    account = upgrade(account);
    version += 1;
  }
  return version === STORAGE_VERSION ? (account as unknown as Account) : null;
}

/** Keeps the demo account in the browser so a reload does not lose the demo. */
export class LocalStorageAccountRepository implements AccountRepository {
  static readonly KEY = "alcancia-demo:account";

  constructor(private readonly storage: KeyValueStorage) {}

  async load(): Promise<Account | null> {
    try {
      const raw = this.storage.getItem(LocalStorageAccountRepository.KEY);
      if (!raw) return null;
      const parsed: unknown = JSON.parse(raw);
      return readAccount(parsed);
    } catch {
      return null;
    }
  }

  async save(account: Account): Promise<void> {
    const stored: StoredAccount = { version: STORAGE_VERSION, account };
    this.storage.setItem(LocalStorageAccountRepository.KEY, JSON.stringify(stored));
  }

  async clear(): Promise<void> {
    this.storage.removeItem(LocalStorageAccountRepository.KEY);
  }
}
