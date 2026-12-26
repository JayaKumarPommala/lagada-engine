Layout strategy test specification:
1. Content-driven card height: floating cards must have measurable natural heights and multiple cards with different content should be allowed to have different heights.
2. Width safety: no floating card narrower than 220px when the viewport still supports multi-column layout.
3. Responsive columns: exile masonry must be 3/2/1 columns at wide/tablet/mobile widths.
4. No page overflow at 1440/1180/1024/820/560/390.
5. Special visual/data modules remain split modules rather than masonry.
This is a browser acceptance test of the current implementation, not a claim that the full dynamic shortest-column algorithm has been implemented yet.