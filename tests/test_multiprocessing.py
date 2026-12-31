import unittest
from unittest.mock import Mock, patch

from cn_sort import process_cn_word as sorter


class MultiprocessSortTest(unittest.TestCase):
    def test_read_consumer_result_before_join(self):
        # Check the queue protocol without risking a hung test on a full pipe.
        producer_result = Mock()
        producer_result.get.return_value = (1, ["人\n"], 1)
        consumer_result = Mock()
        consumer_result.get.return_value = {"人": (1,)}
        consumer = Mock()
        consumer.join.side_effect = consumer_result.get.assert_called_once_with

        with patch.object(sorter, "Queue", side_effect=[Mock(), producer_result, consumer_result]), \
                patch.object(sorter, "Process", side_effect=[Mock(), consumer]):
            words, levels, length = sorter.multiprocess_split_text_list(["人\n"])

        consumer.join.assert_called_once_with()
        self.assertEqual(list(words), ["人\n"])
        self.assertEqual(levels, {"人": (1,)})
        self.assertEqual(length, 1)
