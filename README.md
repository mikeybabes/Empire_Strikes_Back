# Star Wars: The Empire Strikes Back

**Atari · 1985 · Vector arcade game · Annotated Motorola 6809 disassembly**

What happens after the Millennium Falcon escapes the asteroid field? At `$72DF` the game loads `$15`, writes it to the state byte and returns. That tiny sequence sends the player back to wave setup. The interesting part is what the 6809 has changed along the way.

This project grew out of a native Python translation of the arcade game. Following the original program helped us explain details that were difficult to settle by watching a recording, from the number of tow cables issued on Hoth to the way a TIE fighter changes direction. Those findings are collected here in a bank-aware disassembly, with links between the routines, their tables and the RAM they share.

**[Open the annotated listing](ESB_Annotated.asm)** · [Browse the 77 states](State_machine.csv) · [Look up a symbol](Symbols.csv) · [Compare Star Wars](StarWars_spans.csv)

The listing is a reconstruction from the game ROMs and an IDA export. The descriptive names and comments are research annotations. You can read it with a text editor. The Python game, IDA and an assembler are optional.

## Start with one address

Look up `$6287`. Both of these lines are correct.

| Selected page | IDA address | Bytes | Meaning |
|---|---|---|---|
| L0 | `$06287` | `70 23` | A word in [`Data_States`](ESB_Annotated.asm#L1355). State `$27` begins at `$7023`. |
| L1 | `$16287` | `7D 43 20` | The first instruction of [`L1_MathWait`](ESB_Annotated.asm#L14782) tests the status register at `$4320`. |

On the first page, treating those bytes as instructions hides part of the state table. On the second, treating them as data hides the loop that waits for the mathbox to finish. **Keep the page or bank with the address** whenever you take notes.

| Region | Address seen by the 6809 | Start in the linear listing |
|---|---|---|
| Vector ROM | `$3000–$3FFF` | `$03000` |
| I/O and RAM | `$4300–$47FF` and `$4800–$5FFF` | `$04300` and `$04800` |
| Main page L0 | `$6000–$7FFF` and `$A000–$FFFF` | `$06000` and `$0A000` |
| Main page L1 | Same two ranges | `$16000` and `$1A000` |
| Slapstic banks B0–B3 | `$8000–$9FFF` | `$08000`, `$18000`, `$28000`, `$38000` |

The main ROM latch and the Slapstic select their windows independently. Use [Transfers.csv](Transfers.csv) to follow a call that crosses a bank. For example, the initials screen calls `$6108` on L0 to reach [`L1_ReadInitials`](ESB_Annotated.asm#L27845) at `$E29B` on L1.

The right margin of each ROM line records the linear address followed by the original bytes. Search for `[1E29B BE4C74]` to go straight to that example. If a viewer truncates the large listing, download it and search locally by label or address.

## Follow a wave through the dispatcher

Start at [`L0_Dispatch`](ESB_Annotated.asm#L1335). With the direct page set to `$48`, the two-byte instruction `D6 48` reads the current state from `$4848`. Here is the central part of the routine with the address columns removed.

```asm
        ldb     <ESB_State
        cmpb    #$4D
L0_InvalidState:
        bcc     L0_InvalidState
        ldx     #Data_States
        abx
        abx
L0_InvokeState:
        jsr     [,x]
        jmp     L0_MainLoop
```

Each `ABX` adds B to X. Doing it twice converts the state number into an offset in a table of two-byte pointers. The brackets in `JSR [,X]` tell the CPU to fetch the destination address stored at X.

For state `$33`, the calculation is `$6239 + 2 × $33 = $629F`. The bytes there are `72 74`. Read them in big-endian order and you arrive at [`State_WaveComplete`](ESB_Annotated.asm#L3393).

```mermaid
flowchart TD
    Setup["15 · Wave setup"] --> Probes["17 · Hoth probes"]
    Probes --> Walkers["1F · Walkers and generator"]
    Walkers --> Fighters["25 · Falcon and TIE fighters"]
    Fighters --> Rocks["2B · Asteroid field"]
    Rocks --> Escape["2D · Escape and letter award"]
    Escape --> Tally["31–32 · Score tally"]
    Tally --> Save["33 · Raise targets and save checkpoint"]
    Save --> Next["34 · Advance difficulty and wave"]
    Next --> Setup
    Probes -. defeat .-> Result["40 · Check roster qualification"]
    Walkers -. defeat .-> Result
    Fighters -. defeat .-> Result
    Rocks -. defeat .-> Result
    Result -->|qualifies| Initials["41–42 · Enter initials"]
    Result -->|otherwise| Offer["Check advanced start or return to attract"]
    Initials --> Offer
```

The diagram shows the main route in hexadecimal. It omits the intermediate setup, training and defeat screens. The [state directory](State_machine.csv) lists every entry, including `$2F` and `$30`, which share the handler at `$7229`.

### Why the game returns to Hoth

1. [`State_RockExitInit`](ESB_Annotated.asm#L3305) calls the JEDI letter handler. There is no separate 5,000-point quota award on this path.
2. [`State_TallyInit`](ESB_Annotated.asm#L3353) awards 2,500 points. [`State_TallyFrame`](ESB_Annotated.asm#L3367) checks the opening bonus at count 64 and clears its flag at 128.
3. [`State_WaveComplete`](ESB_Annotated.asm#L3393) increments four targets, caps each at 90 and saves the completed wave and four packed-decimal score bytes.
4. The CPU increments the state at `$72C2` and **falls straight through** into [`State_NextWave`](ESB_Annotated.asm#L3441) at `$72C4`. There is no return to the dispatcher between these two handlers.

That fall-through explains why a breakpoint on the dispatcher can miss state `$34`. By the time the dispatcher reads `$4848` again, the state is already `$15`.

### Why two players on wave three can face different odds

The program keeps the wave index at `$4C49`, a running increment at `$4C59` and a difficulty base at `$4C5A`. Completing any of the first three waves increases the increment, then adds it to the base. A direct start skips the earlier additions.

With an initial base of 2, [`State_ProbeDifficulty`](ESB_Annotated.asm#L2625) gives these results on wave three.

| Route to wave three | Base on arrival | Probe index | Calculation | Difficulty |
|---|---:|---:|---|---:|
| Play from wave one | 5 | 2 | 2 × 2 + 5 | 9 |
| Start on wave two | 3 | 2 | 2 × 2 + 3 | 7 |
| Start on wave three | 2 | 2 | 2 × 2 + 2 | 6 |

For higher values, follow the byte arithmetic at `$6C43`. Once the result reaches 32, the game keeps the low five bits and sets bit 4. A result of 32 therefore becomes 16.

## Three small discoveries worth tracing

### Four cables from a counter that starts at three

In [`B0_StockFromKills`](ESB_Annotated.asm#L7505), the code caps the AT-ST tally at 25 and loads B with three. Look closely at the order of the next instructions.

```asm
        ldb     #$03
B0_loc_9576:
        incb
        suba    #$05
        bpl     B0_loc_9576
```

B increases **before** the subtraction. Even zero kills give the player four cables. Five kills give five, and 25 give nine. Follow [`B0_LaunchCable`](ESB_Annotated.asm#L7557) to see the signed aiming calculation, then [`B0_CableCollapse`](ESB_Annotated.asm#L6046) to see the caught walker lose `$0400` of height per update before breakup.

The legs have their own timing. [`Data_JointFrames`](ESB_Annotated.asm#L7321) points to records containing three signed words and a duration byte. A zero duration introduces a loop pointer. The [walker cycle table](Walker_cycles.csv) shows how 36 AT-AT selectors each total 80 ticks, while 28 AT-ST selectors each total 12.

### The TIE fighters have a little language of their own

[`B3_Reinforcements`](ESB_Annotated.asm#L34391) selects a formation sequence. A ship record points to a starting position and a script. [`ESB_ReadPatrol`](ESB_Annotated.asm#L34271) interprets three-byte commands, including its own calls and returns.

| B3 address | Bytes | Interpretation |
|---|---|---|
| `$909A` | `02 92 DD` | Call the patrol subroutine at `$92DD`. |
| `$909D` | `44 00 10` | Move with count 34, turn byte `$00` and motion byte `$10`. |
| `$90A6` | `00 00 04` | Set the condition mask to `$0004`. |

The 237 records begin at [`Patrol_Commands`](ESB_Annotated.asm#L34739). The `FCB` directives keep the original bytes visible while the comments describe the instruction the fighter interpreter sees.

### The twentieth aim check has a voice

[`B0_CountBodyAim`](ESB_Annotated.asm#L6837) increments `$4CD5` on a qualifying AT-AT body check. At 20 it calls sound command `$03`, then stores `$80`. The next `BMI` sees the sign bit and skips the counter. The count measures qualifying aim checks, so holding aim and firing twenty separate shots are different experiments.

One sound remains a useful research question. [`B1_ProtectionExpired`](ESB_Annotated.asm#L19944) sends `$52` when the JEDI timer underflows. The [sound CPU dispatcher](Sound_dispatch.asm) indexes a word at `$FFF0` containing `$9CA7`. That address lies outside the sound ROM windows examined here. The command is confirmed. Its audible result remains open.

## What survived from Star Wars?

The comparison uses the supplied Star Wars program and vector images. [Exact byte spans](StarWars_spans.csv) and [historical symbol comparisons](StarWars_symbols.csv) answer different questions. The first records identical regions. The second checks how well an inherited name fits at a proposed address.

| ESB | Star Wars | What the comparison shows |
|---|---|---|
| L1 `$A426` | SW1 `$6005` | 721 identical bytes beginning with TIE geometry and continuing into adjacent model data. |
| L1 `$6275` | SW `$CDAB` | 60 identical bytes covering shift helpers, mathbox control and matrix setup. |
| B3 `$8A93` | SW `$8B86` | The fighter retirement path has 26 byte-identical instructions out of 27 aligned instructions. The opening load uses a different RAM address. |
| L1 `$E29B` | SW `$CAF3` | Both initials routines locate a character slot. ESB uses `LEAU ,X` where Star Wars uses `TFR X,U`. |

The 182 matching spans include data and partial routines. A particularly instructive case is the inherited `VJTITL` label at L1 `$E8C4`. The matching bytes start inside an instruction that begins at `$E8C3`. Treating that label as a callable entry would give a misleading disassembly.

## Working with the files

| If you want to… | Open |
|---|---|
| Find a routine or RAM variable | [Symbols.csv](Symbols.csv) |
| Translate a label from the original IDA export | [Original_labels.csv](Original_labels.csv) |
| Trace state changes or bank transfers | [State_machine.csv](State_machine.csv) and [Transfers.csv](Transfers.csv) |
| Match a model to its vertex list and vector writer | [Model_directory.csv](Model_directory.csv) |
| Follow a sound from the game to the sound board | [Sound_commands.csv](Sound_commands.csv) and [Sound_dispatch.asm](Sound_dispatch.asm) |
| Follow a high score from insertion to storage | [`L1_InsertScore`](ESB_Annotated.asm#L27789) → [`L1_ReadInitials`](ESB_Annotated.asm#L27845) → [`L1_SaveTopTen`](ESB_Annotated.asm#L28067) |

### Verify the listing

From the extracted folder, run the standard Python 3 checker. The first command needs no external files. The second adds comparison against locally supplied ROM archives.

```console
python verify.py
python verify.py esb.zip starwars.zip
```

[verify.py](verify.py) checks the listing digest, the 102,400 bytes recorded across nine ROM windows, data directives, symbolic references and selected table relationships. With both sets it also checks the ESB images, sound table and all 182 Star Wars spans. Keep the original line endings because the digest covers the entire file.

The assembly uses linear IDA origins alongside 16-bit CPU operands. This edition is intended for reading and analysis. No assembler round trip has been established. A successful byte check cannot establish that every path executes on the cabinet.

### Optional IDA annotations

Open a copy of the matching IDA database and run [ida_esb.py](ida_esb.py) with [map.json](map.json) beside it. The script starts in preview mode. Review the output before setting `APPLY = True`. It checks segment boundaries and ROM digests, keeps user names, appends comments and skips addresses inside existing items. It leaves code and data boundaries unchanged.

The importer has been tested against simulated IDA APIs. A live IDA run and hardware traces for the two candidate transfers through B3 `$8220` and `$82F8` remain outstanding.

## Contributing a correction

Please include the bank, CPU address, bytes and the instruction or table reference that supports the change. For example, a report about `L0 $6287` should include the state index and table base. A report about `L1 $6287` should include the mathbox wait loop. That small distinction makes a finding reproducible.
