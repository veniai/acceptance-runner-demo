# Preview Garden Notes locally

Open `index.html` in a browser to read the note. The page uses local styles and works offline.

When editing the page, check that the heading and note still fit on a narrow screen. Run the same static page check used by CI from the repository root.

```sh
python3 scripts/check-page.py index.html
```

For a visual check, open the page at both 390 and 800 CSS pixels wide. At each width, confirm the “Morning routine” label is legible against the card, the note text is fully visible, and the page has no horizontal scrollbar.
