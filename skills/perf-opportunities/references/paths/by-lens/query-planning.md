# Problems: query-planning (17)

Format: `page | problem`. The page is ../<page>.md.

- count-over-a-sorted-subquery | Count the rows of a subquery that asks for an order.
- different-values-of-a-unique-column | Return the different values of a column that is declared unique.
- expression-for-each-row | Evaluate an arithmetic and logical expression for each row of a table.
- fields-of-packed-records | Read some fields of every record; each field is stored as a length and its bytes, one behind the other.
- filter-on-one-side-of-a-join | Join two tables on a key and keep only the rows with one certain key.
- first-rows-in-the-order-of-an-index | Return the first k rows in the order of a column, among rows that pass a filter.
- index-or-scan-by-a-histogram | Add up the rows of a range, through an index or with a scan of the whole table.
- join-table-from-the-smaller-side | Find all pairs of equal keys of two unsorted lists with a hash table.
- needless-plan-steps | Add up a column of a table that is joined with another one whose columns nobody uses.
- one-name-in-stacked-tables | Find one name in several sorted tables, where newer tables hide or delete names of older ones.
- order-of-conditions-learned | Filter batches of rows by several conditions that must all hold, some of them slow.
- rows-above-the-average-of-their-group | Return the rows whose value is above the average of their own group.
- smallest-k-of-matches-with-an-index | Return the k rows with the smallest values of a column among the rows that match a filter.
- sort-with-a-sorted-first-column | Sort rows by day and time; the rows already arrive in the order of their days.
- sum-per-hashed-key | Add up a value for each 64-bit key with a hash table on one thread.
- table-of-keys-built-and-asked-by-threads | Join two lists: put the keys of the smaller one into a hash table and look up each key of the larger one.
- value-in-constant-list | Mark the rows of a column whose value is in a list of constants that is known only at run time.

Pages in other lists that use a technique of this lens: blocks-that-may-hold-a-wanted-key, entry-in-both-of-two-unsorted-lists, filter-in-front-of-a-table, filter-several-conditions, find-equal-subtrees, first-few-rows-of-each-group, first-rows-when-the-first-column-is-sorted, ids-that-match-several-filters, is-each-id-in-a-small-set, joins-in-a-row-with-filters, machine-with-events, many-active-states, match-wildcard-pattern, names-that-begin-with-wanted-prefixes, one-remembered-move-tested, optional-parts-of-a-packed-header, pairs-of-trees-equal-or-not, pairs-of-trees-prepared-by-threads, patterns-with-fixed-parts, prefilter-rows-by-join-keys, range-query-over-blocks, room-for-powers-of-ten, rows-of-one-year, rules-with-optional-parts, same-filter-over-unchanged-blocks, smallest-and-largest-of-a-sorted-column, smallest-k-with-row, soft-spots-around-random-points, total-over-a-long-moving-window, totals-per-time-bucket, value-for-two-adjacent-ids, wide-rows-in-sorted-order
