import { ZeroClient } from "@zeroxyz/sdk";
const privateKey = process.env.ZERO_PRIVATE_KEY;
const client = privateKey ? ZeroClient.fromPrivateKey(privateKey) : new ZeroClient();
const { capabilities } = await client.search("Google Maps Places searchText");
const target = capabilities.find((c) => c.slug === "google-maps-places-searchtext-73095102");
console.log("target uid:", target?.id, "slug:", target?.slug);

for (const idToTry of [target.id, target.slug]) {
  try {
    const cap = await client.capabilities.get({ id: idToTry });
    console.log(`SUCCESS with id=${idToTry}`);
    console.log(JSON.stringify(cap, null, 2));
    break;
  } catch (err) {
    console.log(`FAILED with id=${idToTry}:`, err.status, err.body);
  }
}
