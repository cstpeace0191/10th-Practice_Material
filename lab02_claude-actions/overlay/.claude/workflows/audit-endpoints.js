export const meta = {
  name: 'audit-endpoints',
  description: '엔드포인트 입력 검증 감사',
}

const auditSchema = {
  type: 'object',
  required: ['file', 'issues'],
  properties: {
    file: { type: 'string' },
    issues: {
      type: 'array',
      items: {
        type: 'object',
        required: ['route', 'param', 'problem'],
        properties: {
          route: { type: 'string' },
          param: { type: 'string' },
          problem: { type: 'string' },
        },
      },
    },
  },
}

phase('파일 탐색')
const found = await agent(
  'backend/src/routes/ 아래의 .py 파일을 나열해줘. __init__.py 는 제외해줘.', {
  schema: { type: 'object', required: ['files'],
    properties: { files: { type: 'array',
      items: { type: 'string' } } } },
})

phase('파일별 감사')
const audits = await pipeline(found.files, file =>
  agent(
    `${file} 의 입력 검증 누락을 찾아줘. ` +
    '쿼리·경로·본문 값이 backend/src/models.py 의 Literal 타입(Category, Priority)이나 ' +
    'Pydantic 모델로 검증되는지 확인하고, 누락된 항목만 보고해줘. ' +
    '파일은 읽기만 하고 수정하지 마. 누락이 없으면 issues 를 빈 배열로 둬.',
    { label: file, schema: auditSchema }),
)

const failed = found.files.filter((_, i) => !audits[i])
if (failed.length) {
  log(`감사 실패 ${failed.length}/${found.files.length}개 (결과 없음, 문제 없음과 다름): ${failed.join(', ')}`)
}

return {
  audited: audits.filter(Boolean),
  failed,
}
