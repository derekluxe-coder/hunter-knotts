import fs from 'fs';
import { readGedcom } from 'read-gedcom';
const buf = fs.readFileSync('C:/users/derek/hunter-knotts/record/hunter-knotts.ged');
const g = readGedcom(buf);
const i = g.getIndividualRecord('@P0194@');
const n = i.getName();
console.log('raw NAME value :', JSON.stringify(n.value()));
console.log('givenName      :', JSON.stringify(n.getGivenName().value()));
console.log('surname        :', JSON.stringify(n.getSurname().value()));
// also a control: a normal person
const c = g.getIndividualRecord('@P0028@').getName();
console.log('CONTROL P0028  :', JSON.stringify(c.value()), JSON.stringify(c.getGivenName().value()), JSON.stringify(c.getSurname().value()));
