# The Empire Strikes Back · 6809 disassembly

Open **ESB_Annotated.asm** to read the game. Search for **Data_States** to start at the 77-way dispatcher. The right margin shows the IDA linear address and original bytes. **Original_labels.csv** maps every label in the supplied export to its current line, including labels that fell in the middle of an instruction.

This is a new reading edition of the supplied IDA disassembly. It uses the supplied ESB program images to recover addresses, repair two collapsed areas and trace code across banks. The native Python translation and its audits supplied the behavioural context. The original export and IDA database are untouched. There are no game changes in this kit.

## Address guide

| Region | CPU addresses | Linear start in this IDA layout |
|---|---|---|
| VROM | $3000–$3FFF | $03000 |
| I/O and RAM | $4300–$47FF and $4800–$5FFF | $04300 and $04800 |
| L0 | $6000–$7FFF and $A000–$FFFF | $06000 and $0A000 |
| L1 | $6000–$7FFF and $A000–$FFFF | $16000 and $1A000 |
| B0, B1, B2, B3 | $8000–$9FFF | $08000, $18000, $28000, $38000 |

The latch and the Slapstic select independent windows. At L0 $600B the return address of a six-byte gate becomes a call into the other page. For instance, $6108 leads to L1 $E29B. At $81D2 the shared-window transfer leads to B1 $922B. Calls to $84CC reach B1 $9185. Follow **Transfers.csv** when a raw instruction appears to point to another bank's code. The blanket assumption that every $8xxx reference goes to B0 creates false functions.

The end of **ESB_Annotated.asm** belongs to bank 3. The main processor reset vector is at L0 $FFFE. **Sound_dispatch.asm** is a separate excerpt from the sound CPU, which has its own address space.

## Reading routes

| Start | What to follow |
|---|---|
| L0 $6226 | Read $4848, check for a state below $4D, double the index, call indirectly through $6239. States $2F and $30 deliberately share $7229. |
| L0 $6842 | Five selection centres, then strict limits on both axes and their sum. $69F5 holds the advanced-start centre. |
| B2 $8632 | Load the seed pointer and initialise five probe records. Follow $88A7 into the selection tables and $915F to the launch gate. |
| B2 $91A8 | The transmission delay uses the table at $91C3. B3 $99E3 propagates positions down the trail. $9C6A contains five ring scales. |
| B0 $8770 | Walker bounds, head rates at $8828, travel at $88F1 and collapse at $88F9. Check $8F51 for the twentieth body-aim warning. |
| B0 $956B | Four cables plus one per five AT-ST kills up to nine. $95C6 triples aim. $904E checks the swept knee region. Height underflow takes the caught walker to $9006. |
| B1 $9BE0 | Generator hold and signed scanner motion. X starts at $9C52. Adding twice the remaining module count selects words at $9C54, $9C56, $9C58 and $9C5A. The fade subtracts eight at $9CC1. |
| B3 $8D85 | Six patrol sequences lead to ten distinct formations. The 237 three-byte commands at $909A–$9360 are interpreted by the routine at $8CD0. Read the MOVE, IF, UNTIL, CALL, RETURN and JUMP comments alongside the original bytes. |
| B2 $9561 | Ten asteroid slots. Capacity at $95CC and delay at $9755 use different clamped indices. The six enemy shot slots remain separate. A surviving shot can reach B1 $94C9 in phase three. The port exercised that path by forcing the handoff. |
| B1 $9573 | Award a JEDI letter. $95F1 subtracts a word from the low part of the timer and propagates borrow into its high byte. $965B holds four decrement values. |
| L0 $71CB | Escape awards a letter. $723E pays 2,500. The tally checks the opening bonus at count 64 and clears its flag at 128. |
| L0 $7274 | Raise all four targets to a maximum of 90, save the completed wave and BCD score, then fall through into $72C4. Only outgoing indices 0, 1 and 2 increase the running step. $72DF selects state $15 again. This is the repeat path after the field. |
| L0 $7439 | Validate the roster, insert a qualifying score, then test the high byte of $4C74. A pending entry goes to state $41. Otherwise the Knight and checkpoint tests control the advanced offer. |
| L1 $E29B | Read the slot at $4C73 separately from the word at $4C74. After three characters the scan starts at RUB. END eventually saves 70 bytes at $E458. The 25 factory records at $E48E include fifteen positions outside that persistent prefix. |

## What carried over from Star Wars

**StarWars_spans.csv** gives 182 byte-identical spans with inclusive endpoints and a SHA-256 for each. The comparison used the supplied 136021 set with the 214 program, the 102, 203, 104 and 206 fixed ROMs and the 105 vector ROM. SW0 and SW1 denote the two halves of the 214 program. SW denotes the fixed or vector window. No external symbol source was assumed.

| ESB | Star Wars | Evidence |
|---|---|---|
| L1 $A426–$A6F6 | SW1 $6005–$62D5 | 721 bytes match, beginning with the TIE point list and extending into neighbouring model data. This is a data match. |
| L1 $6275–$62B0 | SW $CDAB–$CDE6 | 60 bytes match across shift helpers, the mathbox start and wait sequence and the unit-matrix code. MWAIT itself begins at L1 $6287. |
| L0 $C6C2–$C74D | SW $D7CB–$D856 | 140 matching bytes beginning at the inherited MOOLAH label. The span includes material beyond the first return. |
| L1 $E29B | SW $CAF3 | Both GETINT paths load a pointer, add the character index and choose a keyboard region. ESB uses $4C74 and $4C73, then LEAU ,X. Star Wars uses $4AEC and $4AEE, then TFR X,U. |
| B3 $8A93 | SW $8B86 | CPURET has 27 aligned instructions in the comparison window. 26 match exactly. |
| L1 $E8C4 | SW $B9F2 | The inherited VJTITL marker lands inside the instruction beginning at $E8C3. Even matching bytes here do not establish a callable title routine. |

Exact spans start from unique 20-byte Star Wars windows with at least six distinct values. The search extends equal bytes in both directions within each region, trimming long runs of constant padding. Matches may include data, individual operands or portions of several routines. A missing match does not establish ESB authorship. **StarWars_symbols.csv** checks inherited names at their proposed addresses, considering both pages where applicable. It counts consecutive equal bytes up to 256 and aligned mnemonic/size pairs up to 60 or a control-flow stop. These are local measurements. The historical percentages in its final column come from the input file.

## Corrections to the export

- L0 $627F, $6283 and $6287 are inside the state pointer table. The similarly numbered routines on L1 are distinct.
- The missing 16 bytes at L0 $C4CA–$C4D9 form the sound transmitter. It has a bounded wait and writes zero on timeout. The conditional entry at $C4DA checks $4CCA.
- At L0 $EAE2 the actual sequence is ANDA direct $35, STA direct $33. The collapsed label IRQ_0 at $EAE3 covered an operand and the next opcode. The IRQ vector at $FFF8 reads $6005.
- The pointer table at B0 $932C addresses animation records with a six-byte pose and one duration byte. A zero duration leads to a loop pointer. **Walker_cycles.csv** records each selector. The 36 AT-AT selectors from $04 through $27 take 80 ticks each. The 28 AT-ST selectors from $28 through $43 take 12 each.
- L1 $D6CD, $D713 and $D736 select a writer, vertex count and point list for the same model ID. **Model_directory.csv** uses decimal IDs. Several share writers or geometry. A direct-page switch to $4E explains the short operands in the vector writers.

## The extra sound command

The previous capture covered $01 through $51. **Sound_commands.csv** keeps those original classifications and adds a separate row for $52. B1 $962A calls L0 $C675 on JEDI timer underflow, after clearing the timer. The L1 equivalent stub is $66CB. Both load A with $52 and jump to the unconditional transmitter.

The receiver at sound CPU $FDBC compares B with $53 and branches on unsigned higher. It therefore accepts $52. Two ABX instructions index $FF4C + 2 × $52 = $FFF0, whose word is $9CA7 in this set. That address falls outside the ROM windows used here. A live sound-board trace would be needed to establish the bus response and audible result. No recording or sound function has been assigned. The main program also uses indirect cue tables at $643B and $6CEB, which explains empty direct-call entries for some mapped cues.

## Optional IDA overlay

1. Keep **map.json** next to **ida_esb.py**. Open a copy of the matching IDB or I64 database and let analysis finish.
2. Run **ida_esb.py** using File → Script file. The shipped setting is `APPLY = False`. Review the preview counts and skipped addresses in Output.
3. If the layout and byte checks pass, change `APPLY` to `True` in your working copy and run again. Set `RENAME_AUTOMATIC = False` to keep IDA's generated names as well.
4. Run the preview once more to see outstanding conflicts. A comment already carrying the ESB marker is preserved on repeat runs.

All eleven segment boundaries and nine ROM digests must match before changes start. The overlay keeps user names, skips item tails, avoids duplicate names and appends to ordinary comments. It does not delete items, force decoding, change types, patch bytes, save the database or rebuild cross-references. The corrected code and table splits are in the reading edition. In an old database a tail can remain part of an incorrect item until you redefine it. The importer was exercised with simulated IDA APIs for preview, apply, conflict handling, repeated application and mismatch rejection. Live IDA execution remains untested.

## Verification and limits

Run `python verify.py` from the extracted folder with standard Python 3. For an independent comparison, run `python verify.py esb.zip starwars.zip` with your own matching sets. The second set is optional. The verifier checks the shipped listing digest, linear byte columns, named references, data directives, tables, animation loops and jump destinations. With both archives it also compares the ESB images, sound table words and all Star Wars matches. No ROM archives are included.

This is a banked research listing. The linear ORG values and 16-bit machine operands serve different purposes. Verification covers the recorded bytes and selected decoding invariants. It does not assemble the text or demonstrate that every decoded path runs. Untyped FCB spans may include unreachable or indirect code. Generic names preserve uncertainty, including some attract and service states. Two short transfers following B3 reads at $9875 and $98B1 have plausible same-bank handlers at $9CF2 and $89AC. They are flagged as candidates pending a Slapstic bus trace.

**Symbols.csv** indexes named annotations and their listing lines. **State_machine.csv** is the state directory. **Original_labels.csv** retains search terms from the supplied export even where its auto-generated names were misleading. For preservation, the original input hash and per-window hashes are in **map.json**. The listing contains original program bytes and is intended for private research.
