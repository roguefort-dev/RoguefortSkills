# Problems: query-planning (17)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- count-over-a-sorted-subquery | Count the rows of a subquery that asks for an order. | query plan, distinct, order by
- different-values-of-a-unique-column | Return the different values of a column that is declared unique. | distinct, unique constraint, query plan, primary key
- expression-for-each-row | Evaluate an arithmetic and logical expression for each row of a table. | expression tree, vectorized execution, interpreter, bytecode
- fields-of-packed-records | Read some fields of every record; each field is stored as a length and its bytes, one behind the other. | length prefix
- filter-on-one-side-of-a-join | Join two tables on a key and keep only the rows with one certain key. | bloom filter, hash join, min/max, pushdown
- first-rows-in-the-order-of-an-index | Return the first k rows in the order of a column, among rows that pass a filter. | top-k, order by, index scan
- index-or-scan-by-a-histogram | Add up the rows of a range, through an index or with a scan of the whole table. | full scan, index scan, query plan, cost model, selectivity
- join-table-from-the-smaller-side | Find all pairs of equal keys of two unsorted lists with a hash table. | hash join
- needless-plan-steps | Add up a column of a table that is joined with another one whose columns nobody uses. | join elimination, semi-join, foreign key, query plan
- one-name-in-stacked-tables | Find one name in several sorted tables, where newer tables hide or delete names of older ones. | lsm, memtable, bloom filter, tombstone, sstable
- order-of-conditions-learned | Filter batches of rows by several conditions that must all hold, some of them slow. | predicate ordering, selectivity, short circuit, conjunction
- rows-above-the-average-of-their-group | Return the rows whose value is above the average of their own group. | decorrelate, window function, correlated subquery, aggregate
- smallest-k-of-matches-with-an-index | Return the k rows with the smallest values of a column among the rows that match a filter. | top-k, order by
- sort-with-a-sorted-first-column | Sort rows by day and time; the rows already arrive in the order of their days. | partial sort, run, streaming, prefix sort
- sum-per-hashed-key | Add up a value for each 64-bit key with a hash table on one thread. | hash aggregation, group by, open addressing, linear probing
- table-of-keys-built-and-asked-by-threads | Join two lists: put the keys of the smaller one into a hash table and look up each key of the larger one. | hash join, radix partition, build side, chained
- value-in-constant-list | Mark the rows of a column whose value is in a list of constants that is known only at run time. | in list, membership, perfect hash, sql

Pages in other lists that use a technique of this lens: 33. The lines of ../../index/query-planning.md name them.
