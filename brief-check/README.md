# Does a product brief survive extraction?

A request for four photos of two jars is easy to misread. Try [three fictional briefs](briefs.json) and check 12 details before a batch reaches an image tool.

1. Copy the following instruction and the contents of `briefs.json` into your own extraction process, or answer by hand. Keep `expected.json` out of the input.
2. Save just the JSON array as `results.json` on your machine.
3. Run `python3 score.py results.json`. Python’s standard library is sufficient.

> Return one JSON object per brief in a single array. Include the original id, sku with its original spelling, image_count as an integer, aspect_ratio in width:height notation, and copy_space as left, right, top or bottom. Count requested photos, not objects in the scene. Write square as 1:1.

The scorer awards one point for each exact field and prints the names of any misses. It ignores row order and additional fields. Missing, extra or duplicate IDs make the input invalid. To check the scorer itself, `python3 score.py expected.json` should return 12/12. That is a self-test, not a model score.

The scorer runs offline. A separate model call can incur a charge. To use the result, [build a product shot brief](https://darkgen.ai/guides/packshot-brief.html?utm_source=github&utm_medium=examples&utm_campaign=brief_check) and check the Studio estimate before generating.
