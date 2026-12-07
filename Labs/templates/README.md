# Lab skeletons

Start every lab folder from the files here.

| File | Copy to |
|---|---|
| `lab_README.md` | `Labs/dayNN/README.md` or `Labs/modules/<ID>/README.md` |
| `lab_notebook.ipynb` | the same folder, with the name of the lab |

## Start the lab of a day

Run the commands from the root of this repository.

```bash
mkdir -p Labs/day01/sketches Labs/day01/solutions
cp Labs/templates/lab_README.md Labs/day01/README.md
cp Labs/templates/lab_notebook.ipynb Labs/day01/model_budgets.ipynb
sed -i 's/Day NN/Day 01/g' Labs/day01/README.md Labs/day01/model_budgets.ipynb
```

Then write the content. The placeholder text is in capital letters. Replace
every capital placeholder.

## Rules

1. Write only measured numbers. Use a number from the source and name the
   source, or write "measure in the lab".
2. The section `## Credits` of the lab README names the sources. Each reused
   file has one row in `ATTRIBUTION.md`.
3. Add each new package to `Labs/requirements.txt` and each tool version to
   `Labs/VERSIONS.md`.
4. Add one row for the lab to the index in `Labs/README.md`.
