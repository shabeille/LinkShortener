A very basic (albeit terrible) server which decodes HTTP requests and redirects them according to a json file.

To run, `python main.py [port]`. Remember that ports lower than 1024 require elevated privileges to run.  
You also need a `lookups.json` in the same folder, which should look something like this:  
```json
{
  "/" : "https://shalo.dev",
  "/test" : "https://example.com",
  "/robots.txt" : "https://shalo.dev/robots.txt"
}
```  
Essentially, just a dictionary of path:url  

By default, the program refreshes its knowledge of the json file every 10 minutes (600 seconds), but you can pass in `-t` or `--time` to change that to a custom value in seconds

Plans for the future
----
- Add ability to pass in a custom json file path
- Let you add/modify/delete entries from the json file while the program is running