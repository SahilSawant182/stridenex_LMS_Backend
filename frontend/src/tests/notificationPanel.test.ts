import { describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { ref } from 'vue'

const { alerts } = vi.hoisted(() => ({
	alerts: [
		{
			name: 'batch-drop',
			type: 'Batch',
			document_type: 'LMS Batch',
			subject: '<strong>Teena Gupta</strong> has dropped from your batch',
			email_content: 'Teena withdrew from the batch.',
			link: '/lms/batches/productivity-tools-batch#students',
			creation: '2026-11-03 13:42:11',
			read: 0,
			from_user_details: {},
		},
		{
			name: 'batch-start',
			type: 'Alert',
			document_type: 'LMS Batch',
			subject: 'Your batch Big Data Analytics starts today!',
			email_content: 'Your batch starts today. Join the session.',
			link: '/lms/batches/big-data-analytics',
			creation: '2026-11-03 13:43:11',
			read: 0,
			from_user_details: {},
		},
	],
}))

vi.mock('frappe-ui', async () => {
	const { defineComponent } = await import('vue')
	const stub = defineComponent({ template: '<div><slot /></div>' })
	return { Avatar: stub, Button: stub, TabButtons: stub, Tooltip: stub }
})

vi.mock('@vueuse/core', () => ({ onClickOutside: vi.fn() }))
vi.mock('@/stores/sidebar', () => ({
	useSidebar: () => ({ isSidebarCollapsed: false }),
}))
vi.mock('@/utils/composables', () => ({
	useScreenSize: () => ({ isMobile: ref(false) }),
}))
vi.mock('@/utils', () => ({ decodeEntities: (value: string) => value }))
vi.mock('@/stores/notifications', () => ({
	panelVisible: ref(true),
	closeNotifications: vi.fn(),
	notifications: { data: alerts, reload: vi.fn() },
	markAsRead: { submit: vi.fn() },
	markAllAsRead: { submit: vi.fn() },
}))

vi.stubGlobal('__', (text: string) => text)

describe('Batch notifications', () => {
	it('shows the correct category and action for batch drop and start reminders', async () => {
		const router = createRouter({
			history: createMemoryHistory(),
			routes: [
				{
					path: '/lms/batches/:batchName',
					name: 'BatchDetail',
					component: { template: '<div />' },
				},
			],
		})
		await router.push('/lms/batches/productivity-tools-batch')
		await router.isReady()
		const { default: NotificationPanel } = await import(
			'@/components/Notifications/NotificationPanel.vue'
		)

		const wrapper = mount(NotificationPanel, {
			global: {
				plugins: [router],
				provide: { $dayjs: () => ({ fromNow: () => 'just now' }) },
				mocks: { __: (text: string) => text },
				stubs: { teleport: true, EmptyStateLayout: true },
			},
		})

		expect(wrapper.text()).toContain('Batch')
		expect(wrapper.text()).toContain('View Discussion')
		expect(wrapper.text()).not.toContain('Batch Discussion')
		expect(wrapper.text()).toContain('Reminder')
		expect(wrapper.text()).toContain('View Batch')

		await wrapper.findAll('button[type="button"]')[0].trigger('click')
		await flushPromises()
		expect(router.currentRoute.value.name).toBe('BatchDetail')
		expect(router.currentRoute.value.hash).toBe('#students')

		await wrapper.findAll('button[type="button"]')[1].trigger('click')
		await flushPromises()
		expect(router.currentRoute.value.params.batchName).toBe('big-data-analytics')
	})
})
