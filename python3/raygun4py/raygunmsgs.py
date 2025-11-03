import sys
import os
import inspect
import jsonpickle
from raygun4py import __version__

try:
    import multiprocessing
    USE_MULTIPROCESSING = True
except ImportError:
    USE_MULTIPROCESSING = False

import platform
from datetime import datetime
from raygun4py import http_utilities


class RaygunMessageBuilder(object):

    def __init__(self):
        self.raygunMessage = RaygunMessage()

    def new(self):
        return RaygunMessageBuilder()

    def build(self):
        return self.raygunMessage

    def set_machine_name(self, name):
        self.raygunMessage.details['machineName'] = name
        return self

    def set_environment_details(self, extra_environment_data):
        self.raygunMessage.details['environment'] = {
            "environmentVariables": dict(os.environ),
            "runtimeLocation": sys.executable,
            "runtimeVersion": 'Python ' + sys.version
        }

        # Wrap these so we gracefully fail if we cannot access the system details for any reason
        try:
            self.raygunMessage.details['environment']["processorCount"] = (
                multiprocessing.cpu_count() if USE_MULTIPROCESSING else "n/a"
            )
        except Exception: # pragma: no cover
            pass

        try:
            self.raygunMessage.details['environment']["architecture"] = platform.architecture()[0]
        except Exception: # pragma: no cover
            pass

        try:
            self.raygunMessage.details['environment']["cpu"] = platform.processor()
        except Exception: # pragma: no cover
            pass

        try:
            self.raygunMessage.details['environment']["oSVersion"] = "%s %s" % \
                (platform.system(), platform.release())
        except Exception: # pragma: no cover
            pass

        if extra_environment_data is not None:
            merged = extra_environment_data.copy()
            merged.update(self.raygunMessage.details['environment'])
            self.raygunMessage.details['environment'] = merged

        return self

    def set_exception_details(self, raygunExceptionMessage):
        self.raygunMessage.details['error'] = raygunExceptionMessage
        return self

    def set_client_details(self):
        self.raygunMessage.details['client'] = {
            "name": "raygun4py",
            "version": __version__,
            "clientUrl": "https://github.com/MindscapeHQ/raygun4py"
        }
        return self

    def set_customdata(self, user_custom_data):
        if type(user_custom_data) is dict:
            self.raygunMessage.details['userCustomData'] = user_custom_data
        return self

    def set_tags(self, tags):
        if type(tags) is list or tuple:
            self.raygunMessage.details['tags'] = tags
        return self

    def set_request_details(self, request):
        if not request:
            return self

        rg_request_details = http_utilities.build_wsgi_compliant_request(request)
        self.raygunMessage.details['request'] = rg_request_details

        return self


    def set_version(self, version):
        self.raygunMessage.details['version'] = version
        return self

    def set_user(self, user):
        if user is not None:
            self.raygunMessage.details['user'] = user
        return self


class RaygunMessage(object):

    def __init__(self):
        self.occurredOn = datetime.utcnow()
        self.details = {}

    def get_error(self):
        return self.details['error']

    def get_details(self):
        return self.details


class RaygunErrorMessage(object):

    def __init__(self, exc_type, exc_value, exc_traceback, options):
        """TODO: Implement this function"""
        self.className = exc_type.__name__ if exc_type else None
        self.message = str(exc_value) if exc_value else None
        self.stackTrace = []
        
        # Build stack trace from traceback
        if exc_traceback:
            tb = exc_traceback
            while tb:
                frame = tb.tb_frame
                filename = frame.f_code.co_filename
                line_number = tb.tb_lineno
                method_name = frame.f_code.co_name
                
                stack_frame = {
                    'lineNumber': line_number,
                    'className': None,
                    'fileName': filename,
                    'methodName': method_name
                }
                
                # Add local variables if options allow it
                if options and options.get('transmitLocalVariables', False):
                    stack_frame['localVariables'] = self._get_locals(frame)
                
                self.stackTrace.append(stack_frame)
                tb = tb.tb_next

    def get_classname(self):
        """TODO: Implement this function"""
        return self.className

    def _get_locals(self, frame):
        """TODO: Implement this function"""
        try:
            local_vars = {}
            for key, value in frame.f_locals.items():
                try:
                    # Try to serialize the value to ensure it's JSON-serializable
                    serialized = jsonpickle.encode(value, unpicklable=False)
                    local_vars[key] = jsonpickle.decode(serialized)
                except:
                    # If serialization fails, just store the string representation
                    local_vars[key] = str(value)
            return local_vars
        except:
            return {}
