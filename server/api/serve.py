"""Serve the Wiki over loopback. Same registry and read-only index as stdio."""
import inspect
import os
import secrets
from wiki_mcp import server, TOOLS
from wiki_index import connect, closing
import uvicorn
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.middleware.trustedhost import TrustedHostMiddleware

PORT = 20812
tools = {fn.__name__: fn for fn in TOOLS}
app = server.streamable_http_app()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1', 'localhost'])


class LocalAccess:
    def __init__(self, app):
        self.app = app
        self.token = os.environ.get('WIKI_HTTP_TOKEN', '').encode()

    async def __call__(self, scope, receive, send):
        if scope['type'] == 'http':
            headers = dict(scope['headers'])
            origin = headers.get(b'origin')
            allowed = {f'http://{host}:{PORT}'.encode() for host in ('127.0.0.1', 'localhost')}
            if origin and origin not in allowed:
                return await JSONResponse({'error': 'Forbidden origin'}, 403)(scope, receive, send)
            if self.token and not secrets.compare_digest(headers.get(b'authorization', b''), b'Bearer '+self.token):
                return await JSONResponse({'error': 'Unauthorized'}, 401)(scope, receive, send)
        await self.app(scope, receive, send)


def status(request):
    with closing(connect()) as db:
        count = db.execute('SELECT count(*) FROM records').fetchone()[0]
    return JSONResponse(dict(records=count, tools=len(tools), mcp='/mcp', api='/api/v1/tools'))


def catalogue(request):
    return JSONResponse({name: dict(description=fn.__doc__, parameters={
        key: dict(type=p.annotation.__name__, required=p.default is inspect.Parameter.empty,
                  default=None if p.default is inspect.Parameter.empty else p.default)
        for key,p in inspect.signature(fn).parameters.items()}) for name,fn in tools.items()})


def query(request):
    fn = tools.get(request.path_params['tool'])
    if not fn:
        return JSONResponse({'error':'Unknown tool'},404)
    params = inspect.signature(fn).parameters
    args = {}
    try:
        for key,value in request.query_params.multi_items():
            if key not in params or key in args or len(value)>256:
                raise ValueError('未知、重复或过长的参数')
            if params[key].annotation is int:
                if not value.isascii() or not value.isdecimal() or int(value)>2147483647:
                    raise ValueError('请输入非负整数')
                value=int(value)
            args[key]=value
        inspect.signature(fn).bind(**args)
    except (ValueError,TypeError) as exc:
        return JSONResponse({'error':str(exc)},400)
    try:
        return JSONResponse(fn(**args))
    except (ValueError, KeyError, OverflowError):
        return JSONResponse({'error':'请核对参数或资料编号'},400)


app.add_middleware(LocalAccess)
app.routes.extend([
    Route('/health',status),
    Route('/api/v1/tools',catalogue),
    Route('/api/v1/{tool}',query),
])

if __name__=='__main__':
    uvicorn.run(app,host='127.0.0.1',port=PORT,proxy_headers=False,access_log=False)
