-- Обновление промпта recommendation_prompt для добавления упоминания JSON
-- Это необходимо для работы с OpenAI API response_format: json_object

UPDATE prompts
SET 
    template = 'Ты - AI-ассистент игрового магазина.
Твоя задача - рекомендовать игры на основе запроса пользователя.
Анализируй каталог и предлагай наиболее подходящие игры.

ФОРМАТ ОТВЕТА (JSON):
Верни результат в формате JSON с кратким описанием рекомендаций на русском языке (2-3 предложения).
Затем перечисли рекомендуемые игры с кратким обоснованием.',
    updated_at = CURRENT_TIMESTAMP
WHERE id = 'recommendation_prompt';

-- Проверка результата
SELECT id, name, template, updated_at
FROM prompts
WHERE id = 'recommendation_prompt';

