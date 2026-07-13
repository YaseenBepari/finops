/** SessionStorage-backed API key vault.
 *  Keys are stored ONLY in the browser — never sent to any backend. */

export interface StoredKey {
  id: string;
  providerId: string;
  key: string;
  label: string;
  environment: "Development" | "Staging" | "Production";
  createdAt: number;
  extra?: Record<string, string>;
}

const STORAGE_KEY = "finops_api_keys";

function read(): StoredKey[] {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function write(keys: StoredKey[]) {
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(keys));
}

export function getAllKeys(): StoredKey[] {
  return read();
}

export function addKey(entry: Omit<StoredKey, "id" | "createdAt">): StoredKey {
  const keys = read();
  const newKey: StoredKey = {
    ...entry,
    id: crypto.randomUUID(),
    createdAt: Date.now(),
  };
  keys.push(newKey);
  write(keys);
  return newKey;
}

export function removeKey(id: string) {
  write(read().filter((k) => k.id !== id));
}

export function clearAllKeys() {
  sessionStorage.removeItem(STORAGE_KEY);
}
