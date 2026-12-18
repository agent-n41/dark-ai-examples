# Prepare a product photo batch for review

A coffee shop needs a catalog thumbnail and a banner for a ceramic dripper, a portrait of a glass server and photos for two more products. The cup lacks a reference and rights clearance. The jar needs three shots with approval for only two. This [n8n workflow](packshot-review.json) separates the three usable shot briefs from the two corrections and gives the reviewer one ZIP.

## Try it with the included products

1. In a new n8n workflow, choose **⋯ → Import from File** and select `packshot-review.json`. Leave it inactive.
2. Select **Execute workflow**. Open **Download review pack** and download the binary output `shot-review.zip`.
3. Extract the ZIP. Open `review.html` in a browser to read or print the exceptions, composition directions and signoff checks. Import `shot-list.csv` into a spreadsheet with the columns set to text to preserve ratios and IDs.
4. In **Enter product requests**, change `approvedBatchUsd` from `"1.00"` to `"0.74"`. Run again. The three eligible shots need $0.75 in this fictional example, so all four products now wait.

The template needs only n8n with its built-in JavaScript Code nodes enabled. It calls no outside service. No account with a studio, real files, API key or activation is required. The sample filenames are labels. Your n8n instance can retain inputs and output files, so only use approved product data.

## Use your own list

Replace the fixed JSON in **Enter product requests**. Use one batch of 1–50 products that share an estimated cost per complete run. Split requests with different rates into separate batches and set a separate approved cap for each.

| Field | Enter |
| --- | --- |
| `estimatePerRunUsd` | Your current estimate for one full run per requested shot. The sample $0.25 is fictional. |
| `approvedBatchUsd` | Total approval for the whole batch. |
| `products[].sku` | Unique ID of 2–40 characters. Start with an ASCII letter and use letters, digits, underscores or hyphens. Comparison ignores case and surrounding spaces. |
| `product` and `details` | One product name up to 100 characters and one line of visual directions up to 400. Include meaningful shape, finish or lighting details. |
| `reference` | One JPG, JPEG, PNG or WebP filename up to 100 characters. Start with a letter or digit. Use letters, digits, underscores or hyphens before the extension. Keep the actual file with the reviewer. |
| `rightsApproved` | Set the boolean `true` only after a human has confirmed permission. The workflow cannot check rights or open the reference. |
| `seed` | A whole number from 1 to 2147483647. The plan repeats the seed across a product's shots. |
| `formats` | Choose each crop at most once. `grid` targets 1:1, `portrait` 4:5 and `banner` 16:9. |
| `approvedUsd` | Approved total for this SKU across its requested shots. |
| `avoid` | Optional one-line list of unwanted elements, up to 150 characters. |

Use positive decimal strings below 100000 with at most six fractional digits for all three monetary fields. Use plain text without control characters or leading `=`, `+`, `-` or `@`. Syntactically invalid JSON stops in the editor. A missing rate, missing cap for the entire batch or an invalid list size generates a single batch exception.

## Review and hand off

- A `HOLD` row lists what to fix. Duplicated SKUs are all held. A product above its cap gets no partial allocation. Fix the source JSON, then rerun the entire batch.
- A `REVIEW` row suggests one square master with room for its target crop. The reviewer should compare the reference, confirm permissions and check the current price before ordering work. Crop the finished image separately.
- For DarkGen Product Ad Packshot Studio, the three columns `Product Brief`, `Exclude Artifacts` and `Packshot Seed` match the manual inputs. A seed cannot guarantee exact reproducibility. Other studios can use the same brief.
- Sum **Planned USD** once per shot. **SKU cap USD** repeats for each shot and should never be summed. Grouping by SKU helps assign one product to one reviewer.
- The template never reserves funds, checks a balance, uploads an image or starts generation. Repeated runs create fresh reports. Keep one approved copy and avoid assigning a shot twice.

Tested by importing and executing the exact template in n8n 2.50.12 with synthetic data. No community nodes are required.

## Sample output

[Download the shot list](shot-list.csv) or save [the printable review](review.html) and open it locally. Both use the sample batch. The DarkGen team built this workflow with AI assistance.
