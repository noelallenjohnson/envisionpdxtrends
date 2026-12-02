"""Places shown on the Job Trends page. County = BLS/Census FIPS code. ces = which monthly payroll survey area feeds the current estimate."""
COUNTIES=[  # key, FIPS, name, group, monthly-survey source
 ('MULT','41051','Multnomah County','Portland area','MSA'),
 ('WASH','41067','Washington County','Portland area','MSA'),
 ('CLACK','41005','Clackamas County','Portland area','MSA'),
 ('CLARK','53011','Clark County, WA','Portland area','MSA'),
 ('LANE','41039','Lane County','Elsewhere in Oregon','OR'),
 ('MARION','41047','Marion County','Elsewhere in Oregon','OR'),
 ('DESCH','41017','Deschutes County','Elsewhere in Oregon','OR'),
 ('JACK','41029','Jackson County','Elsewhere in Oregon','OR'),
 ('UMAT','41059','Umatilla County','Elsewhere in Oregon','OR'),
 ('CROOK','41013','Crook County','Elsewhere in Oregon','OR'),
]
REF=[('OR','41000','Oregon','Reference','OR'),('US','US000','United States','Reference','US')]
ALL=COUNTIES+REF
KEYS=[a[0] for a in ALL]; FIPS={a[0]:a[1] for a in ALL}; NAME={a[0]:a[2] for a in ALL}; GROUP={a[0]:a[3] for a in ALL}; CES_SRC={a[0]:a[4] for a in ALL}

# Other Oregon counties: drawn on the map only (no estimate, projection or detail).
OREGON_FIPS={'41001':'Baker','41003':'Benton','41005':'Clackamas','41007':'Clatsop','41009':'Columbia','41011':'Coos','41013':'Crook','41015':'Curry','41017':'Deschutes','41019':'Douglas','41021':'Gilliam','41023':'Grant','41025':'Harney','41027':'Hood River','41029':'Jackson','41031':'Jefferson','41033':'Josephine','41035':'Klamath','41037':'Lake','41039':'Lane','41041':'Lincoln','41043':'Linn','41045':'Malheur','41047':'Marion','41049':'Morrow','41051':'Multnomah','41053':'Polk','41055':'Sherman','41057':'Tillamook','41059':'Umatilla','41061':'Union','41063':'Wallowa','41065':'Wasco','41067':'Washington','41069':'Wheeler','41071':'Yamhill','53011':'Clark, WA'}
MAP_ONLY=[('M'+f,f,n+(' County' if 'WA' not in n else ''),'Map only','') for f,n in OREGON_FIPS.items() if f not in FIPS.values()]
