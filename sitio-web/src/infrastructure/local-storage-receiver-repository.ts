import type { ReceiverRepository, ReceiverState } from "@/application/whatsapp";
import type { KeyValueStorage } from "./local-storage-account-repository";

const STORAGE_VERSION = 2;

/** Version 1 receivers had no contributors (F10). */
function upgradeFromV1(byPhone: Record<string, ReceiverState>): Record<string, ReceiverState> {
  return Object.fromEntries(
    Object.entries(byPhone).map(([phone, state]) => [
      phone,
      { ...state, receiver: { ...state.receiver, contributors: state.receiver.contributors ?? [] } },
    ]),
  );
}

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
      if (!stored.byPhone) return {};
      if (stored.version === STORAGE_VERSION) return stored.byPhone;
      if (stored.version === 1) return upgradeFromV1(stored.byPhone);
      return {};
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
