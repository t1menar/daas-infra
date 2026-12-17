-- Детерминированный seed звезды для AC-MCP-010.
-- Запускать на отдельной базе: скрипт перезаписывает организацию 00000000-0000-4000-8000-000000000001.
-- Центр и 201 сосед n-001..n-201. У каждого соседа http-интеграция на center.
-- Фиксированные uuid. Повторный запуск заменяет те же строки.
-- Мок и фикстуры n-* не используются. Состояние уже после resolve.

BEGIN;

DELETE FROM integration
WHERE source_service_id IN (
  SELECT id FROM service WHERE tenant_id = '00000000-0000-4000-8000-000000000002'
);
DELETE FROM graph_node
WHERE tenant_id = '00000000-0000-4000-8000-000000000002';
DELETE FROM service
WHERE tenant_id = '00000000-0000-4000-8000-000000000002';
DELETE FROM tenant
WHERE id = '00000000-0000-4000-8000-000000000002';
DELETE FROM organization
WHERE id = '00000000-0000-4000-8000-000000000001';

INSERT INTO organization (id, slug, name)
VALUES (
  '00000000-0000-4000-8000-000000000001',
  'mcp-star',
  'mcp star'
);

INSERT INTO tenant (id, org_id, name)
VALUES (
  '00000000-0000-4000-8000-000000000002',
  '00000000-0000-4000-8000-000000000001',
  'star'
);

INSERT INTO service (id, tenant_id, name, repo_url)
VALUES (
  '00000000-0000-4000-8000-00000000c100',
  '00000000-0000-4000-8000-000000000002',
  'center',
  'https://example.com/mcp-star/center'
);

INSERT INTO graph_node (id, kind, service_id, tenant_id, label)
VALUES (
  '00000000-0000-4000-8001-00000000c100',
  'service',
  '00000000-0000-4000-8000-00000000c100',
  '00000000-0000-4000-8000-000000000002',
  'center'
);

INSERT INTO service (id, tenant_id, name, repo_url)
SELECT
  ('00000000-0000-4000-8000-' || lpad(i::text, 12, '0'))::uuid,
  '00000000-0000-4000-8000-000000000002',
  'n-' || lpad(i::text, 3, '0'),
  'https://example.com/mcp-star/n-' || lpad(i::text, 3, '0')
FROM generate_series(1, 201) AS g(i);

INSERT INTO graph_node (id, kind, service_id, tenant_id, label)
SELECT
  ('00000000-0000-4000-8001-' || lpad(i::text, 12, '0'))::uuid,
  'service',
  ('00000000-0000-4000-8000-' || lpad(i::text, 12, '0'))::uuid,
  '00000000-0000-4000-8000-000000000002',
  'n-' || lpad(i::text, 3, '0')
FROM generate_series(1, 201) AS g(i);

INSERT INTO integration (
  id,
  source_service_id,
  target_service_id,
  kind,
  sync_mode,
  method,
  endpoint,
  description_ru,
  confidence,
  target_alias,
  direction
)
SELECT
  ('00000000-0000-4000-8002-' || lpad(i::text, 12, '0'))::uuid,
  ('00000000-0000-4000-8000-' || lpad(i::text, 12, '0'))::uuid,
  '00000000-0000-4000-8000-00000000c100',
  'http',
  'sync',
  'GET',
  '/center',
  'Вызов центра.',
  'medium',
  'center',
  'out'
FROM generate_series(1, 201) AS g(i);

COMMIT;
