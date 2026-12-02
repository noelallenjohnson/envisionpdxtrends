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
