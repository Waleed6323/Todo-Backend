from django.db import connections
from django.test.runner import DiscoverRunner

class PostgresSafeTestRunner(DiscoverRunner):
    def teardown_databases(self, old_config, **kwargs):
        # Ensure all DB connections are closed before Django drops the test DB
        for conn in connections.all():
            try:
                conn.close()
            except Exception:
                # We don't want teardown to explode due to a close() issue
                pass
        return super().teardown_databases(old_config, **kwargs)