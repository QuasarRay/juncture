# Identity audit: 6abe0a2

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Candidate API and layout

- Pair commit: `6abe0a2e47e557660c2be1113fd9a2c7f61e7ec2`
- Candidate source commit: `4468e0da0766c4027e8bfc4777a1d808549e6cd8`
- Candidate tree: `84700388d6de40b7d0692108516ca5cb4c49c568`
- `python Roadmap/identity.py <candidate> --rev 6abe0a2e47e557660c2be1113fd9a2c7f61e7ec2`: **0 static differences**.
- Focused declaration checks for `libs/langgraph/langgraph/managed/base.py` and `libs/langgraph/langgraph/channels/last_value.py`: **0 differences**.

The candidate keeps upstream Python owners, names, declarations, and repository paths. Its changed loaders and the wheel builder are implementation details behind those existing owners.

## Native projection

- Native source commit: `2827438c57b99e2787955d5ccf9e0225408239b4`
- Native source tree: `7d06b9fefc1b1a07169a7e2d7e4f339b68a35e55`
- Required native paths: **199**.
- Present: **24**.
- Missing: **175**.
- Extra: **0**.
- Workspace membership mismatches: **1**.

`python Roadmap/identity.py <candidate> --rev 6abe0a2e47e557660c2be1113fd9a2c7f61e7ec2 --paired` verifies the second-parent native input and reports these remaining projection differences. The incomplete Rust tree blocks full native API and repository parity.
