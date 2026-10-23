
"""
FILE: chat/views.py
PURPOSE: The chat API endpoints.

POST /api/chat/                    -> send a message, get the AI's reply
GET  /api/chat/conversations       -> list my conversations
GET  /api/chat/conversations/<id>  -> all messages of one conversation
"""

from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.groq import AIError, ask_ai
from .models import Conversation, Message
from .serializers import (
    ChatRequestSerializer,
    ConversationDetailSerializer,
    ConversationSerializer,
    MessageSerializer,
)

SYSTEM_PROMPT = (
    "You are StudyMate, a friendly and patient study assistant for students. "
    "Explain concepts simply with examples. If the student writes in Bengali "
    "or Banglish, reply in the same style."
)

HISTORY_LIMIT = 10


class ChatView(APIView):
    def post(self, request):
        # 1. Validate input
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        text = serializer.validated_data["message"]
        conv_id = serializer.validated_data.get("conversation_id")

        # 2. Get an existing conversation or create a new one
        is_new = conv_id is None

        if conv_id:
            conversation = get_object_or_404(
                Conversation,
                id=conv_id,
                user=request.user,
            )
        else:
            conversation = Conversation.objects.create(
                user=request.user,
                title=text[:50],
            )

        # 3. Save the user's message
        user_msg = Message.objects.create(
            conversation=conversation,
            role="user",
            content=text,
        )

        # 4. Prepare recent chat history
        recent = list(
            conversation.messages.order_by("-created_at")[:HISTORY_LIMIT]
        )[::-1]

        history = [
            {"role": message.role, "content": message.content}
            for message in recent
        ]

        # 5. Send history to the AI
        prompt = "\n".join(
            f"{'Student' if message['role'] == 'user' else 'StudyMate'}: "
            f"{message['content']}"
            for message in history
        )

        try:
            reply_text = ask_ai(
                prompt,
                system_prompt=SYSTEM_PROMPT,
            )

        except AIError as error:
            if is_new:
                conversation.delete()
            else:
                user_msg.delete()

            return Response(
                {"error": str(error)},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # 6. Save the AI reply
        reply = Message.objects.create(
            conversation=conversation,
            role="assistant",
            content=reply_text,
        )

        # 7. Return the response
        return Response(
            {
                "conversation_id": conversation.id,
                "reply": MessageSerializer(reply).data,
            },
            status=status.HTTP_200_OK,
        )


class ConversationListView(generics.ListAPIView):
    serializer_class = ConversationSerializer

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user)


class ConversationDetailView(generics.RetrieveAPIView):
    serializer_class = ConversationDetailSerializer

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user)

class ConversationDeleteView(APIView):
    def delete(self, request, pk):
        conversation = get_object_or_404(
            Conversation,
            id=pk,
            user=request.user,
        )

        conversation.delete()

        return Response(
            {"message": "Chat history deleted successfully."},
            status=status.HTTP_200_OK,
        )
