import json
from .models import AuditLog, AuditAction


class AuditLogMiddleware:
    """
    Middleware that captures defense audit events for state-changing requests
    (POST, PUT, PATCH, DELETE) to maintain complete chain of custody and DCAA compliance.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Log state mutations performed by authenticated users
        if request.user.is_authenticated and request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
            # Filter out non-business endpoints like static, admin js, etc.
            path = request.path
            if not path.startswith('/static/') and not path.startswith('/media/'):
                action_map = {
                    'POST': AuditAction.CREATE,
                    'PUT': AuditAction.UPDATE,
                    'PATCH': AuditAction.UPDATE,
                    'DELETE': AuditAction.DELETE
                }

                # Attempt to determine entity from path
                segments = [s for s in path.strip('/').split('/') if s]
                entity_type = segments[0].upper() if segments else 'SYSTEM'
                entity_id = segments[1] if len(segments) > 1 and segments[1].isdigit() else ''

                # Sensitive action detection
                action = action_map.get(request.method, AuditAction.UPDATE)
                if 'approve' in path.lower():
                    action = AuditAction.APPROVE
                elif 'reject' in path.lower():
                    action = AuditAction.REJECT
                elif 'disburse' in path.lower() or 'pay' in path.lower():
                    action = AuditAction.DISBURSE

                # Safe representation of payload
                try:
                    payload = {}
                    if request.POST:
                        payload = {k: v for k, v in request.POST.items() if 'password' not in k.lower() and 'token' not in k.lower()}
                    elif request.body and request.content_type == 'application/json':
                        data = json.loads(request.body.decode('utf-8'))
                        payload = {k: v for k, v in data.items() if 'password' not in k.lower() and 'token' not in k.lower()}

                    AuditLog.log_event(
                        user=request.user,
                        action=action,
                        entity_type=entity_type,
                        entity_id=entity_id,
                        entity_repr=f"{request.method} {path} (HTTP {response.status_code})",
                        changes=payload,
                        request=request
                    )
                except Exception:
                    pass

        return response
