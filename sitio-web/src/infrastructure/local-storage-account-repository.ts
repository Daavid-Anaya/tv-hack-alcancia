import type { AccountRepository } from "@/application/ports/account-repository";
import type { Account } from "@/domain/account";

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

const STORAGE_VERSION = 1;

function isStoredAccount(value: unknown): value is StoredAccount {
  return (
    typeof value === "object" &&
    value !== null &&
    "version" in value &&
    value.version === STORAGE_VERSION &&
    "account" in value &&
    typeof value.account === "object" &&
    value.account !== null
  );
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
      return isStoredAccount(parsed) ? parsed.account : null;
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
