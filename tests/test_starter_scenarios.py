import unittest

import chat_context
import starter_scenarios


class StarterScenariosTests(unittest.TestCase):
    def test_academy_setting_supplies_prompt_and_first_message(self):
        user = {"lang": "ru", "history": []}
        greeting = starter_scenarios.start(user, "academy", "cafe")
        self.assertIn("первый день", greeting)
        self.assertEqual(chat_context.snapshot(user)["location"], "cafe")
        self.assertIn("академии", chat_context.instruction(user))

    def test_switching_current_setting_preserves_story_and_history(self):
        history = [{"role": "assistant", "content": "Hello."}]
        user = {"lang": "en", "history": history}
        starter_scenarios.start(user, "longtime_friend", "walk")
        starter_scenarios.apply_setting(user, "phone")
        self.assertEqual(user["history"], history)
        self.assertEqual(user["starter_scenario"], "longtime_friend")
        self.assertEqual(chat_context.snapshot(user)["mode"], "chat")
        self.assertNotIn("chat_location", user)
