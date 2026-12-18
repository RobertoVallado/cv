// Subdomains of robertovallado.dev, shown by the secret `:inventory` command.
// Includes the projects that are commented out on the landing page
// (github.com/RobertoVallado/personal-hub_landing-page), so they stay reachable.
// `onHub: false` marks the ones hidden there. Add or remove entries here.

export interface InventoryItem {
  host: string;
  label: string;
  onHub: boolean;
}

export const INVENTORY: InventoryItem[] = [
  { host: 'robertovallado.dev',                 label: 'Personal hub (landing page)', onHub: true },
  { host: 'cv.robertovallado.dev',              label: 'Curriculum vitae',            onHub: true },
  { host: 'archive.robertovallado.dev',         label: 'Technical notes, knowledge base', onHub: true },
  { host: 'chess.robertovallado.dev',           label: 'Chess Coach (React + Stockfish WASM)', onHub: false },
  { host: 'pensez-espagnol.robertovallado.dev', label: "Apprenez l'espagnol (React i18n template)", onHub: false },
  { host: 'art.robertovallado.dev',             label: 'Art: shop & gallery (coming soon)', onHub: false },
];
