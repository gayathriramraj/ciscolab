import urllib.request,time,json
for i in range(10):
    with urllib.request.urlopen("http://employee-api/search?q=Mira",timeout=4) as response:
        print(json.load(response))
    time.sleep(.25)
