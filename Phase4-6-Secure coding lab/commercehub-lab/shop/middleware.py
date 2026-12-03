from django.conf import settings
class LabHeaders:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        response=self.get_response(request)
        if 'csp' in settings.HARDEN:
            response['Content-Security-Policy']="default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
        if 'headers' in settings.HARDEN:
            response['X-Frame-Options']='DENY'
            response['Permissions-Policy']='camera=(), microphone=(), geolocation=()'
        return response
