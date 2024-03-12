#
#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.

import testtools

from tempest import config
from tempest.lib import decorators

from trove_tempest_plugin.common import utils
from trove_tempest_plugin.common import waiters
from trove_tempest_plugin.tests.api.database.instances import base

CONF = config.CONF


@testtools.skipUnless(CONF.database.db_flavor_ref_alt,
                      'The db_flavor_ref_alt must be specified.')
class ResizeInstanceScenarioTest(base.WithInstanceBaseTest):

    @decorators.idempotent_id('271b32d0-3406-454d-a625-327e8dab5154')
    def test_resize_instance(self):
        # Create a user and a DB as resize works
        db_name = utils.rand_name()
        user_name = utils.rand_name()
        user_password = utils.rand_name()
        self.client.create_database(self.instance_id, name=db_name)
        self.client.create_user(self.instance_id, name=user_name,
                                password=user_password)
        self.client.grant_user_access(self.instance_id, user_name, [db_name])

        databases = self.client.list_databases(self.instance_id)['databases']
        databases = [i['name'] for i in databases if i['name'] != 'sys']

        users = self.client.list_users(self.instance_id)['users']
        instance = self.client.show_db_instance(self.instance_id)['instance']
        self.assertEqual(self.db_flavor_ref, instance['flavor']['id'])

        self.client.resize_db_instance(self.instance_id,
                                       self.db_flavor_ref_alt)
        waiters.wait_for_db_instance_status(self.client, self.instance_id,
                                            'ACTIVE')

        instance = self.client.show_db_instance(self.instance_id)['instance']
        self.assertEqual(self.db_flavor_ref_alt, instance['flavor']['id'])

        databases_upgrade = self.client.list_databases(
            self.instance_id)['databases']
        databases_upgrade = [i['name'] for i in databases_upgrade
                             if i['name'] != 'sys']
        users_upgrade = self.client.list_users(self.instance_id)['users']

        # Ensure users and databases match
        self.assertEqual(databases, databases_upgrade)
        self.assertEqual(users, users_upgrade)
