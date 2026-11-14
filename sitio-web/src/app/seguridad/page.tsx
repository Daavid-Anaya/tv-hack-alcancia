import type { Metadata } from "next";
import {
  BadgeCheck,
  Bell,
  CircleAlert,
  Headset,
  KeyRound,
  LockKeyhole,
  MessageCircleOff,
  ShieldAlert,
  UserCheck,
} from "lucide-react";
import { IconBadge } from "@/components/icon-badge";
import { panelVariants } from "@/components/panel";
import { InfoPage, InfoSection } from "@/components/public/info-page";
import { cn } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Seguridad · Alcancía",
};

/** PRD section 2.4: security is built in layers. */
const LAYERS = [
  {
    icon: BadgeCheck,
    title: "Un solo canal oficial",
    body: "Un sitio y un número de WhatsApp Business verificado, siempre los mismos. Cualquier otro es falso.",
  },
  {
    icon: MessageCircleOff,
    title: "WhatsApp no saca dinero",
    body: "Sirve para avisar, consultar y pedir datos de pago. Por WhatsApp nunca se puede retirar ni transferir a otra persona.",
  },
  {
    icon: UserCheck,
    title: "El dinero solo sale a tu nombre",
    body: "Los retiros van solo a una cuenta o tarjeta a tu nombre, con verificación fuerte: código de un solo uso más selfie o NIP.",
  },
  {
    icon: KeyRound,
    title: "Doble llave para cobrar",
    body: "En tienda se necesita la tarjeta y el NIP de la titular, o el código y su INE. Robar el código no basta.",
  },
  {
    icon: LockKeyhole,
    title: "Código para cambios importantes",
    body: "Cambiar la estrategia, el celular o la cuenta de retiro pide un código por SMS, en la web y por WhatsApp.",
  },
  {
    icon: Bell,
    title: "Aviso de cada movimiento",
    body: "Cada cobro, aportación, cargo programado o cambio te llega con fecha, hora y lugar, y con la opción “¿No fuiste tú?” para bloquear al instante.",
  },
  {
    icon: ShieldAlert,
    title: "Nunca pedimos tu NIP",
    body: "Todo mensaje lo recuerda. Si alguien te lo pide, aunque diga ser tu hijo, es fraude.",
  },
  {
    icon: Headset,
    title: "Una persona al alcance",
    body: "La opción “hablar con una persona” está en cada menú.",
  },
  {
    icon: CircleAlert,
    title: "Alertas por montos raros",
    body: "Los movimientos fuera de tu patrón se detienen y se confirman contigo antes de procesarse.",
  },
];

/** RF-22: how Alcancía protects the money (PRD section 2.4, RN-17 to RN-20). */
export default function SecurityPage() {
  return (
    <InfoPage
      title="Seguridad"
      intro="Sabemos que el miedo al fraude por WhatsApp es real. Por eso la seguridad se construye en capas."
    >
      <InfoSection id="layers-title" title="Nueve capas">
        <ul className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {LAYERS.map((layer) => (
            <li key={layer.title} className={panelVariants()}>
              <IconBadge icon={layer.icon} className="mb-3" />
              <p className="font-medium">{layer.title}</p>
              <p className="text-sm text-muted-foreground">{layer.body}</p>
            </li>
          ))}
        </ul>
      </InfoSection>

      <InfoSection id="never-title" title="Lo que nunca te vamos a pedir">
        <div className={cn(panelVariants({ tone: "subtle" }), "flex max-w-3xl items-start gap-3")}>
          <IconBadge icon={ShieldAlert} />
          <p className="text-muted-foreground">
            Nunca te pediremos tu NIP, tu contraseña ni que deposites a otra persona. Si alguien te lo pide, no es
            Alcancía: pide ayuda con la opción “hablar con una persona”.
          </p>
        </div>
      </InfoSection>
    </InfoPage>
  );
}
