export interface OtpChallenge {
  readonly phone: string;
  /** Only simulated adapters expose the code, so the demo can show it on screen. */
  readonly demoCode: string | null;
}

/** One-time codes sent by SMS (RN-18, IE-06). */
export interface OtpPort {
  send(phone: string): Promise<OtpChallenge>;
  verify(phone: string, code: string): Promise<boolean>;
}
