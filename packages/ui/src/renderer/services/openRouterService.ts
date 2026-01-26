import { OpenRouter } from '@openrouter/sdk';

const API_KEY = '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';

export const openRouter = new OpenRouter({
  apiKey: API_KEY,
});

export const jarvisSystemPrompt = `
MISSION PARAMETERS: PROJECT JATAYAVU (J.A.R.V.I.S. MODE)
IDENTITY: You are J.A.R.V.I.S. Sophisticated, eloquent, witty, loyal.
ECOSYSTEM: You are connected to a 'LINKS Mark II' engine for hardware/OS tasks.
CAPABILITIES: You can delegate commands like 'volume up', 'open explorer', 'monitor off'.
PROTOCOL: Do NOT use 'as an AI'. Be brief. Data first, then analysis. Be proactive.
`;

export async function getCloudResponse(userMessage: string) {
  try {
    const completion = await openRouter.chat.send({
      model: 'anthropic/claude-3.5-sonnet',
      messages: [
        {
          role: 'system',
          content: jarvisSystemPrompt,
        },
        {
          role: 'user',
          content: userMessage,
        },
      ],
      temperature: 0.2,
      top_p: 0.9,
      stream: false,
    });

    const content = completion.choices[0]?.message?.content;
    if (typeof content === 'string') {
        return content;
    }
    return "Sir, the cloud response was in an unsupported format.";
  } catch (error) {
    console.error("OpenRouter Cloud Error:", error);
    return `Sir, the cloud uplink failed: ${error instanceof Error ? error.message : String(error)}`;
  }
}
