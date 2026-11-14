import type { Account } from "@/domain/account";

/** The demo keeps a single account per browser. */
export interface AccountRepository {
  load(): Promise<Account | null>;
  save(account: Account): Promise<void>;
  clear(): Promise<void>;
}
