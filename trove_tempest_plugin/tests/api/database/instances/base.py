from oslo_log import log as logging

from tempest import config

from tempest.lib import exceptions as lib_exc

from trove_tempest_plugin.common import waiters
from trove_tempest_plugin.tests.api.database import base

CONF = config.CONF

LOG = logging.getLogger(__name__)


class WithInstanceBaseTest(base.BaseDatabaseTest):

    def setUp(self):
        # Normally we use the same server with all test cases,
        # but if it has an issue, we build a new one
        super(WithInstanceBaseTest, self).setUp()
        # Check if the server is in a clean state after test
        try:
            waiters.wait_for_db_instance_status(self.client, self.instance_id,
                                                'ACTIVE')
        except lib_exc.NotFound:
            instance = self.create_test_instance()
            self.__class__.instance_id = instance['id']

    @classmethod
    def setup_clients(cls):
        super(WithInstanceBaseTest, cls).setup_clients()
        cls.client = cls.database_instances_client

    @classmethod
    def resource_setup(cls):
        super(WithInstanceBaseTest, cls).resource_setup()
        instance = cls.create_test_instance()
        cls.instance_id = instance['id']
