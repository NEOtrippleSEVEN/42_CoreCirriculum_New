# Bitwise Operation 

> One integer is holding four independant yes/no facts at once. Each value isn't a number you do math on, it's four switches (N, E, S, W) packed into a nibble, rest is mechanical.

>----
### Why Bits? 

- Each cell has 4 walls, each independant open or closed. 

- Instead of 4 booleans, they are packed into one integer (0-15 = 1 hexadecimal).

- State the bit -> direction mapping from `subject.pdf` (bit 0 = N, 1 = E, 2 = S, 3 = W)


Example:

Cell = 0 (0000): open in all directions (an intersection)

Cell = 15 or F (1111): Wall on N,S,E and W (dead-End)

Cell = 11 or B (1011): Walls on N, E and W (opening to the south only)

>Programmers use this appraoch for `Bitmask Representation` to check whether a path can be carves or an agent can move. 

>----
### 4-bit foundation ("Nibbles")

| Hex 	|	Binary	|	Decimal |
|------	|	:-----:	|	:----:	|
|	0	| 	0000	|	0		|
|	1	| 	0001	|	1		|
|	2	|	0010	|	2		|
|	3	|	0011	|	3		|
|	4	|	0100	|	4		|
|	5	|	0101	|	5		|
|	6	|	0110	|	6		|
|	7	|	0111	|	7		|
|	8	|	1000	|	8		|
|	9	|	1001	|	9		|
|	A	|	1010	|	10		|
|	B	|	1011	|	11		|
|	C	|	1100	|	12		|
|	D	|	1101	|	13		|
|	E	|	1110	|	14		|
|	F	|	1111	|	15		|
---------------------------------

#### Doubling Math (Binary to Decimal)

> When reading binary, think of the numbers as doubling from right to left:

- `0000` `1111` = 8 + 4 + 2 + 1 = 15
- `1000` `0001` = 128 + 1 = 129

#### Chuinking Bindary into Hex

> Long strings of bindary are unreadable. To read it , split the byte inot two 4-bit halves and read the hex value

- __Binary__: `1101 0110`
- Left Half: `1101` -> 8 + 4 + 0 + 1 = 13, which is `D`
- Right Half: `0110` -> 0 + 4 + 2 + 0 = 6, which is `6`
- Hex: `D6`

## Four Main Operations 

#### Check a wall - `value & MASK`
