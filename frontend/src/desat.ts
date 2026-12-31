const PREFIX = "voram.";

export function llegir<T>(clau: string, defecte: T): T {
  try {
    const text = localStorage.getItem(PREFIX + clau);
    return text === null ? defecte : (JSON.parse(text) as T);
  } catch {
    return defecte;
  }
}

export function desar(clau: string, valor: unknown): void {
  try {
    if (valor === null) localStorage.removeItem(PREFIX + clau);
    else localStorage.setItem(PREFIX + clau, JSON.stringify(valor));
  } catch {
    return;
  }
}
