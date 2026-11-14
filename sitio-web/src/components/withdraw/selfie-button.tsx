"use client";

import { useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";

const SELFIE_SECONDS = 3;

/** Simulated short selfie for strong verification: counts down, then reports it is ready. */
export function SelfieButton({
  captured,
  onCaptured,
}: {
  readonly captured: boolean;
  readonly onCaptured: () => void;
}) {
  const [countdown, setCountdown] = useState<number | null>(null);
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(
    () => () => {
      if (timer.current) clearInterval(timer.current);
    },
    [],
  );

  const record = () => {
    let remaining = SELFIE_SECONDS;
    setCountdown(remaining);
    timer.current = setInterval(() => {
      remaining -= 1;
      if (remaining > 0) {
        setCountdown(remaining);
        return;
      }
      if (timer.current) clearInterval(timer.current);
      timer.current = null;
      setCountdown(null);
      onCaptured();
    }, 1_000);
  };

  const isRecording = countdown !== null;
  return (
    <Button variant={captured ? "secondary" : "outline"} onClick={record} disabled={isRecording || captured}>
      {isRecording
        ? `Grabando selfie… ${countdown}`
        : captured
          ? "Selfie lista ✓"
          : `Grabar selfie de ${SELFIE_SECONDS} segundos`}
    </Button>
  );
}
