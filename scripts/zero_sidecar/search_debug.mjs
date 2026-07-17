import { ZeroClient } from "@zeroxyz/sdk";
const client = new ZeroClient();
const { capabilities } = await client.search("Google Maps Places searchText");
console.log(JSON.stringify(capabilities, null, 2));
