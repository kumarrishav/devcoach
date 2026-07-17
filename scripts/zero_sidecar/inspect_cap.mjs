import { ZeroClient } from "@zeroxyz/sdk";
const client = new ZeroClient();
const id = process.argv[2];
const cap = await client.capabilities.get({ id });
console.log(JSON.stringify(cap, null, 2));
