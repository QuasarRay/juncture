# Superseded reducer selection pair

Candidate `877f63a9e8a7040eae6a6efc2cb8a5760112e1ec` and native source `ab931af892c9c945e9adc8ff1965713af927663d` are retained as a development intermediate. It introduced the native `Annotated` reducer selector, but the first full native contract run reported **30 passed and 1 failed**. The field table contract caught 1,200 unnecessary reducer probes for a 1,200-field schema containing only plain `int` annotations. That failure motivated the metadata guard in the next candidate, `a2892af23229a7ecbc69b5dca186193936e9de26`.

Do not count this intermediate as passing suite evidence. The failed report is [native-contract-cp312.xml](native-contract-cp312.xml); its paired build and wheel receipts are [pair-build-cp312.json](pair-build-cp312.json) and [wheel-cp312.json](wheel-cp312.json). The passing full results belong to [the corrected a2892af pair](../a2892af/README.md).
