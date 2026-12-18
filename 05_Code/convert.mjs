import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
const {parquetReadObjects} = await import(process.argv[2] ? pathToFileURL(process.argv[2]).href : 'hyparquet')
const folder = 'cache/observations/'
const columns = ['ra','dec','psf_flux','psf_flux_err','psf_flags','warning_flags','is_extended']
for (const name of fs.readdirSync(folder).filter(n=>n.endsWith('.parquet')).sort()) {
  const file = new Uint8Array(fs.readFileSync(folder+name)).buffer
  const rows = await parquetReadObjects({file,columns})
  if (!rows.length || columns.some(k=>!(k in rows[0]))) throw Error(name)
  const values = rows.map(r=>columns.map(c=>r[c]==null ? 'nan' : Number(r[c])).join(','))
  fs.writeFileSync(folder+name+'.csv',[columns.join(','),...values].join('\n'))
}
