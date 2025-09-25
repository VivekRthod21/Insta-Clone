import time 

class LoadTimeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()
        response = self.get_response(request)
        response['X-LoadTime'] = time.time() - start_time
        print(f"LoadTimeMiddleware is called: {response['X-LoadTime']}")
        return response
    
