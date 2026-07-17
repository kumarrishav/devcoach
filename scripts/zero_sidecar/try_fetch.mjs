import { ZeroClient } from "@zeroxyz/sdk";
const privateKey = process.env.ZERO_PRIVATE_KEY;
const client = ZeroClient.fromPrivateKey(privateKey);

const result = await client.fetch(
  "https://googlemaps.mpp.tempo.xyz/places/v1/places:searchText",
  {
    method: "POST",
    headers: {
      "content-type": "application/json",
      "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.rating",
    },
    body: JSON.stringify({ textQuery: "golf driving range near San Francisco" }),
    maxPay: "0.05",
    capabilityId: "cap_zFFme1T92D08zjbUT3gou",
  },
);

console.log("outcome:", result.outcome);
console.log("status:", result.status);
console.log("payment:", JSON.stringify(result.payment));
console.log("warnings:", result.warnings);
console.log("body:", JSON.stringify(result.body, null, 2)?.slice(0, 2000));
if (result.upstreamError) console.log("upstreamError:", JSON.stringify(result.upstreamError));
console.log("error:", result.error ? String(result.error) + "\n" + JSON.stringify(result.error, Object.getOwnPropertyNames(result.error)) : null);
console.log("runTrackingSkipped:", result.runTrackingSkipped);
console.log("full result keys:", Object.keys(result));
