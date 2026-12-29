import inspect
import httpx
print('version', httpx.__version__)
print('signature', inspect.signature(httpx.Timeout))
print('repr', httpx.Timeout.__doc__)
