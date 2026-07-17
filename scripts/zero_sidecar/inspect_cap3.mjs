import { ZeroClient } from "@zeroxyz/sdk";
const privateKey = process.env.ZERO_PRIVATE_KEY;
const client = privateKey ? ZeroClient.fromPrivateKey(privateKey) : new ZeroClient();
const { capabilities } = await client.search("Google Maps Places searchText");
const target = capabilities.find((c) => c.slug === "google-maps-places-searchtext-73095102");
console.log("found:", target?.id, target?.token);
const cap = await client.capabilities.get({ id: target.token });
console.log(JSON.stringify(cap, null, 2));
