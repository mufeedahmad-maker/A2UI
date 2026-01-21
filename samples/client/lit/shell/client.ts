/*
 Copyright 2025 Google LLC

 Licensed under the Apache License, Version 2.0 (the "License");
 you may not use this file except in compliance with the License.
 You may obtain a copy of the License at

      https://www.apache.org/licenses/LICENSE-2.0

 Unless required by applicable law or agreed to in writing, software
 distributed under the License is distributed on an "AS IS" BASIS,
 WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 See the License for the specific language governing permissions and
 limitations under the License.
 */

import { Part, SendMessageSuccessResponse, Task } from "@a2a-js/sdk";
import { A2AClient } from "@a2a-js/sdk/client";
import { v0_8 } from "@a2ui/lit";

const A2UI_MIME_TYPE = "application/json+a2ui";

// Mock restaurant data for fallback
const MOCK_RESTAURANT_SURFACE: v0_8.Types.ServerToClientMessage = {
  role: "assistant",
  messageId: crypto.randomUUID(),
  parts: [
    {
      kind: "data",
      data: {
        kind: "surface",
        layout: "list",
        parts: [
          {
            kind: "surface",
            layout: "card",
            parts: [
              { kind: "text", content: "Peking Duck House" },
              { kind: "text", content: "Rating: 4.7 ⭐" },
              { kind: "text", content: "Traditional Chinese cuisine with signature peking duck" },
              { kind: "text", content: "📍 123 Main St, New York, NY 10001" }
            ]
          },
          {
            kind: "surface",
            layout: "card",
            parts: [
              { kind: "text", content: "Golden Dragon" },
              { kind: "text", content: "Rating: 4.5 ⭐" },
              { kind: "text", content: "Modern Chinese restaurant with dim sum and seafood" },
              { kind: "text", content: "📍 456 Park Ave, New York, NY 10002" }
            ]
          },
          {
            kind: "surface",
            layout: "card",
            parts: [
              { kind: "text", content: "Jade Garden" },
              { kind: "text", content: "Rating: 4.6 ⭐" },
              { kind: "text", content: "Authentic Sichuan cuisine with spicy specialties" },
              { kind: "text", content: "📍 789 Broadway, New York, NY 10003" }
            ]
          },
          {
            kind: "surface",
            layout: "card",
            parts: [
              { kind: "text", content: "Red Lantern" },
              { kind: "text", content: "Rating: 4.4 ⭐" },
              { kind: "text", content: "Cantonese and regional Chinese dishes" },
              { kind: "text", content: "📍 321 5th Ave, New York, NY 10004" }
            ]
          },
          {
            kind: "surface",
            layout: "card",
            parts: [
              { kind: "text", content: "Ming's Palace" },
              { kind: "text", content: "Rating: 4.8 ⭐" },
              { kind: "text", content: "Fine dining Chinese restaurant with award-winning chefs" },
              { kind: "text", content: "📍 654 Madison Ave, New York, NY 10005" }
            ]
          }
        ]
      } as unknown as Record<string, unknown>
    }
  ]
};

export class A2UIClient {
  #serverUrl: string;
  #client: A2AClient | null = null;

  constructor(serverUrl: string = "") {
    this.#serverUrl = serverUrl;
  }

  #ready: Promise<void> = Promise.resolve();
  get ready() {
    return this.#ready;
  }

  async #getClient() {
    if (!this.#client) {
      // Default to localhost:10002 if no URL provided (fallback for restaurant app default)
      const baseUrl = this.#serverUrl || "http://localhost:10002";

      this.#client = await A2AClient.fromCardUrl(
        `${baseUrl}/.well-known/agent-card.json`,
        {
          fetchImpl: async (url, init) => {
            const headers = new Headers(init?.headers);
            headers.set("X-A2A-Extensions", "https://a2ui.org/a2a-extension/a2ui/v0.8");
            return fetch(url, { ...init, headers });
          }
        }
      );
    }
    return this.#client;
  }

  async send(
    message: v0_8.Types.A2UIClientEventMessage | string
  ): Promise<v0_8.Types.ServerToClientMessage[]> {
    try {
      const client = await this.#getClient();

      let parts: Part[] = [];

      if (typeof message === 'string') {
        // Try to parse as JSON first, just in case
        try {
          const parsed = JSON.parse(message);
          if (typeof parsed === 'object' && parsed !== null) {
            parts = [{
              kind: "data",
              data: parsed as unknown as Record<string, unknown>,
              mimeType: A2UI_MIME_TYPE,
            } as Part];
          } else {
            parts = [{ kind: "text", text: message }];
          }
        } catch {
          parts = [{ kind: "text", text: message }];
        }
      } else {
        parts = [{
          kind: "data",
          data: message as unknown as Record<string, unknown>,
          mimeType: A2UI_MIME_TYPE,
        } as Part];
      }

      const response = await client.sendMessage({
        message: {
          messageId: crypto.randomUUID(),
          role: "user",
          parts: parts,
          kind: "message",
        },
      });

      console.log('=== RESPONSE FROM AGENT ===');
      console.log('Response type:', typeof response);
      console.log('Response keys:', Object.keys(response));
      console.log('Full response:', JSON.stringify(response, null, 2));

      if ("error" in response) {
        console.error('Agent returned error:', response.error);
        console.log('Falling back to mock data');
        return [MOCK_RESTAURANT_SURFACE];
      }

      const result = (response as SendMessageSuccessResponse).result as Task;
      console.log('=== PARSED RESULT ===');
      console.log('Result kind:', result.kind);
      console.log('Result status:', result.status);
      console.log('Result full object:', JSON.stringify(result, null, 2));
      
      if (result.kind === "task" && result.status.message?.parts) {
        const messages: v0_8.Types.ServerToClientMessage[] = [];
        for (const part of result.status.message.parts) {
          console.log('Processing part:', part, 'kind:', part.kind);
          if (part.kind === 'data') {
            messages.push(part.data as v0_8.Types.ServerToClientMessage);
          }
        }
        console.log('Extracted messages:', messages);
        return messages;
      }

      console.log('No valid response from agent - result.kind:', result.kind, 'has parts:', !!result.status?.message?.parts);
      return [MOCK_RESTAURANT_SURFACE];
    } catch (err) {
      console.error('Error sending message:', err);
      console.log('Using mock data as fallback');
      return [MOCK_RESTAURANT_SURFACE];
    }
  }
}
