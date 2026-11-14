import type { ReceiverRepository, ReceiverState } from "@/application/whatsapp";
import type { KeyValueStorage } from "./local-storage-account-repository";

const STORAGE_VERSION = 1;

interface StoredReceivers {
  readonly version: number;
  readonly byPhone: Record<string, ReceiverState>;
}

/** Keeps every receiver's card, wallet and chat in one key, so "Reiniciar demo" clears them together. */
export class LocalStorageReceiverRepository implements ReceiverRepository {
  static readonly KEY = "alcancia-demo:receivers";

  constructor(private readonly storage: KeyValueStorage) {}

  private read(): Record<string, ReceiverState> {
    try {
      const raw = this.storage.getItem(LocalStorageReceiverRepository.KEY);
      if (!raw) return {};
      const parsed: unknown = JSON.parse(raw);
      if (typeof parsed !== "object" || parsed === null) return {};
      const stored = parsed as Partial<StoredReceivers>;
      return stored.version === STORAGE_VERSION && stored.byPhone ? stored.byPhone : {};
    } catch {
      return {};
    }
  }

  async load(phone: string): Promise<ReceiverState | null> {
    return this.read()[phone] ?? null;
  }

  async save(state: ReceiverState): Promise<void> {
    const stored: StoredReceivers = {
      version: STORAGE_VERSION,
      byPhone: { ...this.read(), [state.receiver.phone]: state },
    };
    this.storage.setItem(LocalStorageReceiverRepository.KEY, JSON.stringify(stored));
  }

  async clear(): Promise<void> {
    this.storage.removeItem(LocalStorageReceiverRepository.KEY);
  }
}
