const MEMORIA = "voram-1";
const BASICS = ["/", "/manifest.webmanifest", "/carrers.svg", "/fonts/bricolage-grotesque.woff2", "/icones/icona.svg"];

async function preparar() {
  const memoria = await caches.open(MEMORIA);
  const inici = await (await fetch("/", { cache: "reload" })).text();
  await memoria.addAll([...BASICS, ...new Set(inici.match(/\/assets\/[^"]+/g))]);
  await self.skipWaiting();
}

self.addEventListener("install", (esdeveniment) => esdeveniment.waitUntil(preparar()));

self.addEventListener("activate", (esdeveniment) => {
  esdeveniment.waitUntil(
    caches
      .keys()
      .then((noms) => Promise.all(noms.filter((nom) => nom !== MEMORIA).map((nom) => caches.delete(nom))))
      .then(() => self.clients.claim()),
  );
});

async function desar(clau, resposta) {
  if (resposta.ok) (await caches.open(MEMORIA)).put(clau, resposta.clone());
  return resposta;
}

self.addEventListener("fetch", (esdeveniment) => {
  const { request } = esdeveniment;
  if (request.method !== "GET" || new URL(request.url).origin !== location.origin) return;
  if (request.mode === "navigate") {
    esdeveniment.respondWith(fetch(request).then((resposta) => desar("/", resposta)).catch(() => caches.match("/")));
    return;
  }
  esdeveniment.respondWith(
    caches.match(request, { ignoreVary: true }).then((guardada) => guardada ?? fetch(request).then((resposta) => desar(request, resposta))),
  );
});
