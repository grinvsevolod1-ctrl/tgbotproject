from Order.OldOrder.Order_Keyboard import check_buyer_satisfied


async def satisfied_viewmodel(chat_id, order_id):
    await check_buyer_satisfied(chat_id=chat_id, order_id=order_id)