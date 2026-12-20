import re,urllib.request
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36'}
for u in ['https://history.ocl.net/ingersoll/ingersoll-cemeteries/ingersoll-and-area-cemetery-index/',
          'https://history.ocl.net/ingersoll/ingersoll-records/vital-statistics-database/',
          'https://history.ocl.net/ingersoll/ingersoll-newspaper-indexes/ingersoll-tribune-newspaper/']:
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read().decode('utf-8','replace')
        print(u,'->',set(re.findall(r'infodb\.oxfordcounty\.ca/tables/(\w+)',h)))
    except Exception as e: print(u,'FAIL',e)
