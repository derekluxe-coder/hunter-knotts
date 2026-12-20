import re,io,urllib.request
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36'}
u='https://history.ocl.net/ingersoll/ingersoll-newspaper-indexes/ingersoll-chronicle-newspaper/'
h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read().decode('utf-8','replace')
# find Database markup + any urls/endpoints
i=h.find('Database__Input')
print(h[max(0,i-3000):i+3000])
