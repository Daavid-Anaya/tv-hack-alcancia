# Alcancía — sitio web (demo del hackathon)

Frontend de Alcancía. Para el hackathon **solo se construye el frontend**: los socios (remesador, identidad, OXXO, distribuidora, WhatsApp, SMS) se simulan en el navegador. Requisitos en [`../docs/alcancia-srs.md`](../docs/alcancia-srs.md).

## Arrancar

El proyecto usa **pnpm** (el único archivo de bloqueo es `pnpm-lock.yaml`); no uses `npm install`.

```bash
pnpm install
pnpm dev        # http://localhost:3000
pnpm test       # pruebas con Vitest
pnpm lint       # incluye las reglas de arquitectura
pnpm build
```

## Stack

| Capa | Herramienta |
| --- | --- |
| Framework | Next.js 16 (App Router) + TypeScript |
| Estilos y componentes | Tailwind CSS 4 + shadcn/ui |
| Formularios y validación | React Hook Form + Zod |
| Gráficos | Recharts |
| Estado de la demo | `localStorage`, con reinicio y reloj de demo |
| Hosting | Vercel |

Postergado para después del hackathon: backend real con PostgreSQL + Drizzle, base de datos administrada y procesos programados.

## Arquitectura hexagonal

```
src/
├── domain/          # Reglas puras (bolsas, movimientos, RN-03, RN-16). Sin Next.js, React ni infraestructura
├── application/     # Casos de uso (Aportar, Enviar, Retirar…)
│   └── ports/       # Interfaces de los socios: RemitterPort, KycPort, FundPort, MessagingPort, OtpPort…
├── infrastructure/  # Adaptadores simulados que implementan los puertos
├── components/      # UI reutilizable (shadcn/ui en components/ui)
└── app/             # Rutas de Next.js: solo llaman a casos de uso
```

**Regla:** las dependencias apuntan hacia adentro (`app` → `application` → `domain`). ESLint lo hace cumplir (`eslint.config.mjs`):

- `domain` no puede importar Next.js, React, `application`, `infrastructure` ni UI.
- `application` no puede importar `infrastructure`, `app` ni UI.

Cuando exista el backend, se reemplazan los adaptadores de `infrastructure` sin tocar el dominio ni las pantallas.

## Convenciones

- Código, identificadores y comentarios en inglés; textos de la interfaz en español simple (RNF-02).
- Montos de dinero en enteros (centavos), nunca en `float`.
- Recorrido de la demo: F1 → F2 → F3/F4 → F5 → Mi cartera (ver SRS, sección 8).
