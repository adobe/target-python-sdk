# Copyright 2021 Adobe. All rights reserved.
# This file is licensed to you under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License. You may obtain a copy
# of the License at http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR REPRESENTATIONS
# OF ANY KIND, either express or implied. See the License for the specific language
# governing permissions and limitations under the License.
"""Unit tests for target_decisioning_engine.rule_evaluator."""
import unittest

from mock import Mock

from delivery_api_client import Address
from delivery_api_client import MboxRequest
from target_decisioning_engine.rule_evaluator import RuleEvaluator


class TestRuleEvaluator(unittest.TestCase):
    """Check how mbox request details affect rule evaluation."""

    def setUp(self):
        self.evaluator = RuleEvaluator("client", "visitor")
        address = Address(url="https://example.com/checkout",
                          referring_url="https://example.org/campaign")
        self.request = MboxRequest(name="banner", index=0, address=address)

    def _evaluate(self, field, path):
        """Evaluate a single path condition against the mbox address."""
        rule = {
            "condition": {"==": [{"var": field}, path]},
            "consequence": {"name": "banner", "index": 0}
        }
        return self.evaluator.process_rule(rule, {}, "mbox", self.request, [], Mock())

    def test_referring_rule_matches_referring_url(self):
        """A campaign referral should select the banner."""
        self.assertIsNotNone(self._evaluate("referring.path", "/campaign"))

    def test_referring_rule_does_not_match_page_url(self):
        """The checkout page is the destination, not the referrer."""
        self.assertIsNone(self._evaluate("referring.path", "/checkout"))

    def test_page_rule_matches_page_url(self):
        """The page rule should still select the checkout page."""
        self.assertIsNotNone(self._evaluate("page.path", "/checkout"))
