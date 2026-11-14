import type { OtpChallenge, OtpPort } from "@/application/ports/otp-port";

function randomSixDigitCode(): string {
  const [value] = crypto.getRandomValues(new Uint32Array(1));
  return String(value % 1_000_000).padStart(6, "0");
}

/** Demo stand-in for the SMS provider: the code is shown on screen instead of sent. */
export class SimulatedOtp implements OtpPort {
  private readonly pending = new Map<string, string>();

  constructor(private readonly generateCode: () => string = randomSixDigitCode) {}

  async send(phone: string): Promise<OtpChallenge> {
    const code = this.generateCode();
    this.pending.set(phone, code);
    return { phone, demoCode: code };
  }

  async verify(phone: string, code: string): Promise<boolean> {
    const isValid = this.pending.get(phone) === code;
    if (isValid) {
      this.pending.delete(phone);
    }
    return isValid;
  }
}
