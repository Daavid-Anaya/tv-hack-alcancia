import type { Metadata } from "next";
import { Briefcase, Globe, HeartHandshake, Store, UsersRound } from "lucide-react";
import { IconBadge } from "@/components/icon-badge";
import { panelVariants } from "@/components/panel";
import { InfoPage, InfoSection } from "@/components/public/info-page";

export const metadata: Metadata = {
  title: "Para quién · Alcancía",
};

const PEOPLE = [
  {
    icon: Globe,
    name: "Juan, el migrante",
    who: "32 años, vive en Estados Unidos y envía dinero cada quincena, casi siempre de noche.",
    needs: "Construir patrimonio sin trámites y enviar rápido.",
    uses: "Desde la web: se registra con su INE o pasaporte mexicano, envía dinero, autoriza su ahorro programado y ve su cartera y su estrategia.",
  },
  {
    icon: HeartHandshake,
    name: "Doña Mary, la que recibe",
    who: "60 años, vive en una localidad pequeña, sin cuenta de banco ni costumbre de usar apps. Ahorra en tandas.",
    needs: "Cobrar cerca y seguro, guardar una parte y ver su ahorro sin complicaciones.",
    uses: "Por WhatsApp: recibe el aviso, cobra en tienda con su tarjeta y su NIP, abre su cartera con un link seguro y guarda y consulta su ahorro.",
  },
  {
    icon: Store,
    name: "Rosa, que trabaja por su cuenta",
    who: "Comerciante en México, con ingreso irregular; cobra en efectivo.",
    needs: "Aportar cuando le va bien, en efectivo y en montos chicos.",
    uses: "Por la web o WhatsApp pide su código y aporta en efectivo en OXXO, desde $50 pesos.",
  },
  {
    icon: Briefcase,
    name: "Luis, empleado formal",
    who: "Trabaja en una empresa.",
    needs: "Complementar su retiro sin pensarlo.",
    uses: "Desde la web: un ahorro programado cada quincena y su estrategia.",
  },
];

/** RF-22: who Alcancía is for (PRD sections 1 and 3). The people are examples. */
export default function ForWhomPage() {
  return (
    <InfoPage
      title="Para quién"
      intro="Para cualquier persona que quiera ahorrar para su retiro: quien trabaja en una empresa, por su cuenta o en el extranjero."
    >
      <InfoSection id="people-title" title="Cuatro ejemplos">
        <ul className="grid gap-3 md:grid-cols-2">
          {PEOPLE.map((person) => (
            <li key={person.name} className={panelVariants()}>
              <div className="mb-3 flex items-center gap-3">
                <IconBadge icon={person.icon} />
                <p className="text-lg font-medium">{person.name}</p>
              </div>
              <p className="text-sm text-muted-foreground">{person.who}</p>
              <dl className="mt-3 flex flex-col gap-2 text-sm">
                <div>
                  <dt className="font-medium">Qué necesita</dt>
                  <dd className="text-muted-foreground">{person.needs}</dd>
                </div>
                <div>
                  <dt className="font-medium">Cómo usa Alcancía</dt>
                  <dd className="text-muted-foreground">{person.uses}</dd>
                </div>
              </dl>
            </li>
          ))}
        </ul>
      </InfoSection>

      <InfoSection id="family-title" title="Y su familia">
        <div className={panelVariants({ tone: "subtle" })}>
          <div className="flex items-start gap-3">
            <IconBadge icon={UsersRound} />
            <div className="flex flex-col gap-2 text-muted-foreground">
              <p>
                Un familiar, por ejemplo el hijo que vive en Estados Unidos, puede aportar a la cartera de su mamá como{" "}
                <strong className="text-foreground">aportante registrado</strong>.
              </p>
              <p>
                Ella lo acepta, él verifica su identidad y declara su relación. Desde ese momento puede depositar en esa
                cartera, pero no retirar: el dinero aportado es de ella.
              </p>
            </div>
          </div>
        </div>
      </InfoSection>
    </InfoPage>
  );
}
