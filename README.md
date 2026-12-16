# Brand Book Starter

Build a brand system that survives a handoff to another designer, developer, or AI assistant. Free, model-agnostic, and local. No API key, account, or model required.

**Start in five minutes**

1. Open [the fictional Breakwater Works preview](example/preview.html) locally in a browser. It shows a single identity across an introductory card, a document masthead, and a small project tile.
2. Copy [the brand brief](templates/BRAND-BOOK.md), [asset register](templates/ASSET-REGISTER.md), and `example/brand.json`. Replace the example with your own decisions; mark unverified items as pending.
3. Check the color roles and regenerate a preview with Python 3.10+:

   ```sh
   python3 brandbook.py check example/brand.json
   python3 brandbook.py preview example/brand.json -o /tmp/breakwater-preview.html
   python3 -m unittest discover -s tests -v
   ```

4. Paste [the model-neutral handoff](templates/ASSISTANT-HANDOFF.md) into the assistant you already use. Review its output against the brief before publishing.

## What this checks

The checker validates the example token format and verifies a minimum 4.5:1 contrast ratio for the three declared text/surface pairings. The generated preview is a local static file. It does not load remote assets or call a model. Passing the checker is not a full accessibility, licensing, trademark, or claims review.

Breakwater Works is a fictional example, not a customer or an official brand guide for its creator. The example uses system fonts and an original abstract contour mark. No partner logos or proprietary product materials are bundled. Keep private customer guides, assets, and unpublished work in an approved private workspace.

## How it fits with Quotient

Use the brand book on its own or hand it to any assistant. In an optional paid [Quotient](https://quotient.technology/) setup, the same brief can guide teams and agents without tying your standards to a model.

By [Tidal Swing](https://tidalswing.com). Browse the [open-source library](https://github.com/tidalswing).
