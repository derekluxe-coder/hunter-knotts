import fs from 'fs';
import { readGedcom } from 'read-gedcom';
const g = readGedcom(fs.readFileSync('C:/users/derek/hunter-knotts/record/hunter-knotts.ged'));
for (const id of ['@P0194@','@P0028@']) {
  const n = g.getIndividualRecord(id).getName();
  console.log(id, 'valueAsParts ->', JSON.stringify(n.valueAsParts()));
}
