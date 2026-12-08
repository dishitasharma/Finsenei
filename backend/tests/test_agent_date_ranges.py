import unittest
from datetime import date
from unittest.mock import patch
from app.services.agent_service import get_direct_intent
from app.services.agent_service import extract_date_range
from app.services.agent_service import run_finance_agent
from app.services.agent_service import get_date_range_from_history

class TestExtractDateRange(unittest.TestCase):

    @patch("app.services.agent_service.date")
    def test_explicit_month_and_year(self, mock_date):
        mock_date.today.return_value = date(2026, 12, 8)
        mock_date.side_effect = date

        result = extract_date_range("How much did I spend in March 2025?")

        self.assertEqual(result, ("2025-03-01", "2025-03-31"))

    @patch("app.services.agent_service.date")
    def test_this_month(self, mock_date):
        mock_date.today.return_value = date(2026, 12, 8)
        mock_date.side_effect = date

        result = extract_date_range("Show my spending this month")

        self.assertEqual(result, ("2026-12-01", "2026-12-08"))

    @patch("app.services.agent_service.date")
    def test_last_month(self, mock_date):
        mock_date.today.return_value = date(2026, 12, 8)
        mock_date.side_effect = date

        result = extract_date_range("Show my spending last month")

        self.assertEqual(result, ("2026-11-01", "2026-11-30"))

    @patch("app.services.agent_service.date")
    def test_last_seven_days(self, mock_date):
        mock_date.today.return_value = date(2026, 12, 8)
        mock_date.side_effect = date

        result = extract_date_range("Show my spending in the last 7 days")

        self.assertEqual(result, ("2026-12-02", "2026-12-08"))

    @patch("app.services.agent_service.date")
    def test_last_two_weeks(self, mock_date):
        mock_date.today.return_value = date(2026, 12, 8)
        mock_date.side_effect = date

        result = extract_date_range("Show my spending over the last 2 weeks")

        self.assertEqual(result, ("2026-11-25", "2026-12-08"))

    def test_no_date_expression(self):
        result = extract_date_range("Show my overall spending")

        self.assertEqual(result, (None, None))

    def test_month_without_year_uses_previous_occurrence(self):
        result = extract_date_range(
            "Show spending in December",
            today=date(2027, 1, 8),
        )
        self.assertEqual(result, ("2026-12-01", "2026-12-31"))

    def test_last_three_calendar_months(self):
        result = extract_date_range(
            "Show spending in the last 3 months",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, ("2026-09-01", "2026-11-30"))

    def test_this_year(self):
        result = extract_date_range(
            "Show spending this year",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, ("2026-01-01", "2026-12-08"))

    def test_last_year(self):
        result = extract_date_range(
            "Show spending last year",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, ("2025-01-01", "2025-12-31"))

    def test_iso_date_range(self):
        result = extract_date_range(
            "Show spending between 2026-11-01 and 2026-11-30",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, ("2026-11-01", "2026-11-30"))

    def test_named_date_range(self):
        result = extract_date_range(
            "Show spending between 1 November 2026 and 30 November 2026",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, ("2026-11-01", "2026-11-30"))

    def test_invalid_iso_date(self):
        result = extract_date_range(
            "Show spending on 2026-02-30",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, (None, None))

    def test_reversed_date_range(self):
        result = extract_date_range(
            "Show spending between 2026-11-30 and 2026-11-01",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, (None, None))

    def test_unsupported_date_expression(self):
        result = extract_date_range(
            "Show spending during the previous fiscal quarter",
            today=date(2026, 12, 8),
        )
        self.assertEqual(result, (None, None))

    def test_category_breakdown_intent(self):
        result = get_direct_intent(
            "Show my category-wise spending in November 2026"
        )
        self.assertEqual(result, "get_category_breakdown")

    def test_spending_segments_intent(self):
        result = get_direct_intent(
            "Show my spending segments over the last 3 months"
        )
        self.assertEqual(result, "get_spending_segments")

    def test_this_month_category_query_intent(self):
        result = get_direct_intent(
            "Show my category-wise spending this month"
        )
        self.assertEqual(result, "get_category_breakdown")

    def test_follow_up_is_not_directly_routed(self):
        result = get_direct_intent(
            "What about the same spending for those categories?"
        )
        self.assertIsNone(result)

    
    @patch("app.services.agent_service.execute_finance_tool")
    @patch("app.services.agent_service.format_category_breakdown")
    def test_category_query_passes_dates_to_tool(
        self,
        mock_format,
        mock_execute,
    ):
        mock_execute.return_value = {
            "data": []
        }
        mock_format.return_value = "Category breakdown"

        result = run_finance_agent(
            db=None,
            user_id=1,
            message="Show my category-wise spending in November 2026",
        )

        mock_execute.assert_called_once_with(
            db=None,
            user_id=1,
            tool_name="get_category_breakdown",
            start_date="2026-11-01",
            end_date="2026-11-30",
        )

        self.assertEqual(
            result["tools_used"],
            ["get_category_breakdown"],
        )

    
    @patch("app.services.agent_service.execute_finance_tool")
    @patch("app.services.agent_service.format_category_breakdown")
    def test_category_query_passes_dates_to_tool(
        self,
        mock_format,
        mock_execute,
    ):
        mock_execute.return_value = {"data": []}
        mock_format.return_value = "Category breakdown"

        result = run_finance_agent(
            db=None,
            user_id=1,
            message="Show my category-wise spending in November 2026",
        )

        mock_execute.assert_called_once_with(
            db=None,
            user_id=1,
            tool_name="get_category_breakdown",
            start_date="2026-11-01",
            end_date="2026-11-30",
        )

        self.assertEqual(
            result["tools_used"],
            ["get_category_breakdown"],
        )

    @patch("app.services.agent_service.execute_finance_tool")
    @patch("app.services.agent_service.format_spending_segments")
    def test_segments_query_passes_dates_to_tool(
        self,
        mock_format,
        mock_execute,
    ):
        mock_execute.return_value = {"data": []}
        mock_format.return_value = "Spending segments"

        result = run_finance_agent(
            db=None,
            user_id=1,
            message="Show my spending segments over the last 3 months",
        )

        mock_execute.assert_called_once_with(
            db=None,
            user_id=1,
            tool_name="get_spending_segments",
            start_date="2026-09-01",
            end_date="2026-11-30",
        )

        self.assertEqual(
            result["tools_used"],
            ["get_spending_segments"],
        )

    
    @patch("app.services.agent_service.chat_with_ollama")
    @patch("app.services.agent_service.execute_finance_tool")
    def test_unsupported_date_does_not_execute_tool(
        self,
        mock_execute,
        mock_ollama,
    ):
        result = run_finance_agent(
            db=None,
            user_id=1,
            message="Show my category-wise spending during the previous fiscal quarter",
        )

        mock_execute.assert_not_called()
        mock_ollama.assert_not_called()

        self.assertIn(
            "couldn't understand the date range",
            result["answer"],
        )
        self.assertEqual(result["tools_used"], [])

    
    @patch("app.services.agent_service.chat_with_ollama")
    def test_ai_tool_path_passes_date_arguments(
        self,
        mock_ollama,
    ):
        from unittest.mock import Mock, patch
        from app.services.agent_service import TOOL_FUNCTIONS

        mock_category_tool = Mock(return_value={"total": 5000})

        mock_ollama.side_effect = [
            {
                "tool_calls": [
                    {
                        "function": {
                            "name": "get_category_breakdown",
                            "arguments": {
                                "start_date": "2026-11-01",
                                "end_date": "2026-11-30",
                            },
                        }
                    }
                ]
            },
            {
                "content": "Your November spending was 5000.",
                "tool_calls": [],
            },
        ]

        history = [
            type(
                "Message",
                (),
                {"role": "user", "content": "Show my spending"},
            )()
        ]

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_category_breakdown": mock_category_tool},
        ):
            result = run_finance_agent(
                db=None,
                user_id=1,
                message="Show the category breakdown for November",
                history=history,
            )

        mock_category_tool.assert_called_once_with(
            db=None,
            user_id=1,
            start_date="2026-11-01",
            end_date="2026-11-30",
        )

        self.assertEqual(
            result["tools_used"],
            ["get_category_breakdown"],
        )

    
    def test_follow_up_recovers_previous_date_range(self):
        history = [
            type(
                "Message",
                (),
                {
                    "role": "user",
                    "content": "Show my spending in November 2026",
                },
            )()
        ]

        result = get_date_range_from_history(
            history=history,
            current_message="Break it down by category",
        )

        self.assertEqual(
            result,
            ("2026-11-01", "2026-11-30"),
        )

    def test_explicit_new_date_range_replaces_previous_range(self):
        history = [
            type(
                "Message",
                (),
                {
                    "role": "user",
                    "content": "Show my spending in November 2026",
                },
            )()
        ]

        result = get_date_range_from_history(
            history=history,
            current_message="What about October 2026?",
        )

        self.assertEqual(
            result,
            ("2026-10-01", "2026-10-31"),
        )

    def test_all_time_request_does_not_inherit_previous_dates(self):
        history = [
            type(
                "Message",
                (),
                {
                    "role": "user",
                    "content": "Show my spending in November 2026",
                },
            )()
        ]

        result = get_date_range_from_history(
            history=history,
            current_message="Show my all-time spending",
        )

        self.assertEqual(result, (None, None))

    
    @patch("app.services.agent_service.chat_with_ollama")
    def test_ai_tool_path_inherits_previous_date_range(
        self,
        mock_ollama,
    ):
        from unittest.mock import Mock, patch
        from app.services.agent_service import TOOL_FUNCTIONS

        mock_category_tool = Mock(return_value={"total": 5000})

        mock_ollama.side_effect = [
            {
                "tool_calls": [
                    {
                        "function": {
                            "name": "get_category_breakdown",
                            "arguments": {},
                        }
                    }
                ]
            },
            {
                "content": "Here is your November category breakdown.",
                "tool_calls": [],
            },
        ]

        history = [
            type(
                "Message",
                (),
                {
                    "role": "user",
                    "content": "Show my spending in November 2026",
                },
            )()
        ]

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_category_breakdown": mock_category_tool},
        ):
            result = run_finance_agent(
                db=None,
                user_id=1,
                message="Break it down by category",
                history=history,
            )

        mock_category_tool.assert_called_once_with(
            db=None,
            user_id=1,
            start_date="2026-11-01",
            end_date="2026-11-30",
        )

        self.assertEqual(
            result["tools_used"],
            ["get_category_breakdown"],
        )

    
    @patch("app.services.agent_service.chat_with_ollama")
    def test_ai_tool_path_does_not_inherit_dates_for_all_time(
        self,
        mock_ollama,
    ):
        from unittest.mock import Mock, patch
        from app.services.agent_service import TOOL_FUNCTIONS

        mock_category_tool = Mock(return_value={"total": 5000})

        mock_ollama.side_effect = [
            {
                "tool_calls": [
                    {
                        "function": {
                            "name": "get_category_breakdown",
                            "arguments": {},
                        }
                    }
                ]
            },
            {
                "content": "Here is your all-time category breakdown.",
                "tool_calls": [],
            },
        ]

        history = [
            type(
                "Message",
                (),
                {
                    "role": "user",
                    "content": "Show my spending in November 2026",
                },
            )()
        ]

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_category_breakdown": mock_category_tool},
        ):
            result = run_finance_agent(
                db=None,
                user_id=1,
                message="Show my all-time spending by category",
                history=history,
            )

        mock_category_tool.assert_called_once_with(
            db=None,
            user_id=1,
            start_date=None,
            end_date=None,
        )

        self.assertEqual(
            result["tools_used"],
            ["get_category_breakdown"],
        )

    
    @patch("app.services.agent_service.chat_with_ollama")
    def test_ai_tool_path_rejects_incomplete_date_range(
        self,
        mock_ollama,
    ):
        from unittest.mock import Mock, patch
        from app.services.agent_service import TOOL_FUNCTIONS

        mock_category_tool = Mock(return_value={"total": 5000})

        mock_ollama.side_effect = [
            {
                "tool_calls": [
                    {
                        "function": {
                            "name": "get_category_breakdown",
                            "arguments": {
                                "start_date": "2026-11-01",
                            },
                        }
                    }
                ]
            },
            {
                "content": "The date range was incomplete.",
                "tool_calls": [],
            },
        ]

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_category_breakdown": mock_category_tool},
        ):
            result = run_finance_agent(
                db=None,
                user_id=1,
                message="Show my November spending",
                history=[
                    type(
                        "Message",
                        (),
                        {"role": "user", "content": "Hello"},
                    )()
                ],
            )

        mock_category_tool.assert_not_called()

        self.assertEqual(
            result["tools_used"],
            [],
        )




if __name__ == "__main__":
    unittest.main()