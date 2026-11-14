/** Time source; the demo clock will replace it to advance time (T2). */
export interface Clock {
  now(): Date;
}

export interface IdGenerator {
  next(): string;
}
