# Who gets paid when an AI buys a service?

[Back to Knot Satoshi](../README.md) · Research proposal · No coding or wallet required

Imagine you ask an AI assistant to estimate a painting job. It needs current paint prices. A supplier offers a price list for a small fee. You set a spending limit and the assistant handles the purchase.

**Who earns money from that job, and who needs to keep money on hand for the next one?** Those are two different questions. Knot Satoshi gives us a place to explore both with test money.

## Follow one purchase

Start with 100 imaginary credits. Give the assistant permission to buy one price list from one supplier for up to 12 credits, including fees.

| Step | What happens | Credits left |
| --- | --- | ---: |
| Ask | The assistant requests the price list. | 100 |
| Check | The supplier quotes 10. Moving the money costs 1. The total fits the limit. | 100 |
| Pay | The supplier receives 10 and the payment intermediary earns 1. | 89 |
| Deliver | The assistant checks the receipt and saves the price list. | 89 |
| Retry | The connection drops. The assistant uses the same receipt to retrieve the list again. | 89 |

Try changing the fee to 3. The total would be 13, so the assistant should stop before paying. You keep all 100 credits.

These numbers illustrate a design. Actual fees vary. A receipt can show that money moved. It cannot establish that the supplier sent accurate prices.

## Where the value goes

An app can charge for preparing the estimate, a supplier can charge for data, and a hosting company can charge for running the server. The web rules that let them communicate, such as HTTP, give no one an automatic share of the sale.

Bitcoin adds an asset people can hold. **Owning BTC gives you no automatic cut of that 11-credit purchase.** On Bitcoin, miners can collect transaction fees. On Lightning, a payment network built on Bitcoin, operators can earn fees for forwarding payments. A person running an ordinary verifying node earns no automatic payment.

The research hypothesis is that if many independent assistants use Bitcoin to pay one another, they or their payment providers may need to keep more BTC available. That could create sustained demand even as individual AI companies come and go.

### A quick test of the idea

Imagine ten assistants each paying 10 credits to a supplier. Ignore fees for this exercise.

- **Pay together.** All ten must have funds ready at once. Together they need 100 credits.
- **Take turns.** After each job the supplier spends the 10 credits hiring the next assistant. The next assistant can reuse those credits to buy its own price list. Just 10 credits can cover all ten purchases if the money returns in time.

Both groups bought 100 credits of price lists. The second example depends on extra return payments. A supplier that keeps its earnings breaks that loop. This is why we should measure balances and waiting times alongside sales.

## Where Bitcoin fits

AI models can run without Bitcoin. The choice here is how software pays for a service.

| Approach | How the supplier gets paid |
| --- | --- |
| Prepaid account | The supplier subtracts credits from an existing balance. |
| Bitcoin with Lightning and L402 | The supplier sends a Lightning invoice. The assistant pays and presents proof to get access. |
| A stablecoin using x402 | In Coinbase’s example, the assistant pays in USDC, a token designed to track the US dollar. |

If providers can handle rising sales with the same small balance, or customers prefer prepaid accounts or stablecoins, the case for growing BTC demand weakens. Even growing BTC balances would leave the fair price of Bitcoin an open question. Differences between AI company valuations and Bitcoin’s market value alone cannot establish coordinated price manipulation.

## What we can test in Knot Satoshi

The [private lab](../README.md#re-run-the-original-private-e2e-lab) already exercises transfers between two nodes and checks that the result survives a restart. A node is a computer running the network software. The separate `knottest` development network can be reset. Its test coins are separate from real BTC.

**Proposed first experiment** — Use the private lab with a simulated buyer and supplier. A script can play the assistant while we test the spending rules. No live AI account or real funds are needed.

1. Give the buyer a test balance. Record both wallets’ starting balances.
2. Request a sample price list with a unique order number. Check the supplier, price and actual network fee against the approved limit before sending.
3. Confirm the supplier received the agreed amount. Save the order number, payment record and sample price list together.
4. Restart the buyer and repeat the same order. Check that it retrieves the result without a second payment. If payment status is unknown, pause and check the existing transfer.
5. Try a fresh order above the limit. Verify that neither wallet changes.

**Pass condition** — One approved order produces one payment and one retrievable result. The buyer spends the price plus the recorded fee. The supplier receives the price. A retry or rejected order costs zero.

Then repeat the ten-buyer exercise and record the smallest starting balance that completes all orders, total fees, time spent waiting and any failures. Count any return payments separately. These measurements describe the lab setup. Testing Lightning would require a separate integration, and measuring real-world BTC demand would require adoption and balance data from actual services.

## Further reading

- [Lightning Labs on L402](https://docs.lightning.engineering/the-lightning-network/l402) explains how a service checks payment before granting access.
- [Lightning liquidity](https://docs.lightning.engineering/the-lightning-network/liquidity) explains why funds must be available in the right place.
- [Lightning routing fees](https://docs.lightning.engineering/the-lightning-network/pathfinding/channel-fees) explains who earns a fee.
- [Coinbase on x402](https://www.coinbase.com/developer-platform/discover/launches/monetize-apis-on-x402) walks through a USDC purchase.
