using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Data;
using System.Drawing;
using System.Linq;
using System.Net.Http;
using System.Net.NetworkInformation;
using System.Reflection;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Text.Json;

namespace MagnetogramClient
{
    public partial class Form1 : Form
    {
        // Эндпоинт API (замените на реальный)
        private const string ApiEndpoint = "https://example.com/api/auth";

        // Элементы управления
        private Panel authPanel;
        private TextBox txtLogin;
        private TextBox txtPassword;
        private Button btnLogin;
        private Label lblWelcome;
        private Button btnExit;

        // Данные авторизации
        private string _login;
        private string _password;
        private string _macAddress;
        private string _appVersion;

        // Таймер для периодической проверки
        private Timer _accessTimer;

        // HTTP-клиент (один экземпляр на всё приложение)
        private readonly HttpClient _httpClient = new HttpClient();

        public Form1()
        {
            InitializeComponent();
            InitializeCustomComponents();
            _accessTimer = new Timer { Interval = 20000 }; // 20 секунд
            _accessTimer.Tick += AccessTimer_Tick;

            // Получение MAC-адреса и версии приложения при запуске
            _macAddress = GetMacAddress();
            _appVersion = GetAppVersion();
        }

        private void InitializeCustomComponents()
        {
            // Настройка формы
            this.Text = "Авторизация";
            this.Size = new System.Drawing.Size(400, 250);
            this.StartPosition = FormStartPosition.CenterScreen;

            // Панель авторизации
            authPanel = new Panel
            {
                Dock = DockStyle.Fill,
                Padding = new Padding(20)
            };

            Label lblLogin = new Label { Text = "Логин:", Location = new System.Drawing.Point(20, 30), AutoSize = true };
            txtLogin = new TextBox { Location = new System.Drawing.Point(100, 27), Width = 200 };

            Label lblPassword = new Label { Text = "Пароль:", Location = new System.Drawing.Point(20, 70), AutoSize = true };
            txtPassword = new TextBox { Location = new System.Drawing.Point(100, 67), Width = 200, PasswordChar = '*' };

            btnLogin = new Button { Text = "Войти", Location = new System.Drawing.Point(100, 110), Width = 100 };
            btnLogin.Click += BtnLogin_Click;

            authPanel.Controls.AddRange(new Control[] { lblLogin, txtLogin, lblPassword, txtPassword, btnLogin });
            this.Controls.Add(authPanel);
        }

        // Основной интерфейс (показывается после успешного входа)
        private void ShowMainInterface()
        {
            // Скрываем панель авторизации
            authPanel.Visible = false;

            // Создаём элементы основного окна
            lblWelcome = new Label
            {
                Text = $"Добро пожаловать, {_login}!",
                AutoSize = true,
                Location = new System.Drawing.Point(20, 20)
            };
            btnExit = new Button
            {
                Text = "Выход",
                Location = new System.Drawing.Point(20, 60),
                Width = 100
            };
            btnExit.Click += (s, e) => Application.Exit();

            this.Controls.Add(lblWelcome);
            this.Controls.Add(btnExit);
            this.Text = "Главное окно";
        }

        // Получение MAC-адреса первого активного сетевого интерфейса (не loopback)
        private string GetMacAddress()
        {
            try
            {
                foreach (NetworkInterface ni in NetworkInterface.GetAllNetworkInterfaces())
                {
                    if (ni.OperationalStatus == OperationalStatus.Up &&
                        ni.NetworkInterfaceType != NetworkInterfaceType.Loopback)
                    {
                        return ni.GetPhysicalAddress().ToString();
                    }
                }
                return "00-00-00-00-00-00";
            }
            catch
            {
                return "00-00-00-00-00-00";
            }
        }

        // Получение версии приложения из Assembly
        private string GetAppVersion()
        {
            return Assembly.GetExecutingAssembly().GetName().Version?.ToString() ?? "1.0.0";
        }

        // Классы для сериализации/десериализации JSON
        private class AuthRequest
        {
            public string Login { get; set; }
            public string Password { get; set; }
            public string MacAddress { get; set; }
            public string AppVersion { get; set; }
        }

        private class AuthResponse
        {
            public bool Success { get; set; }
            public string Token { get; set; }
            public string Message { get; set; }
        }

        // Отправка запроса авторизации
        private async Task<bool> Authenticate(string login, string password)
        {
            try
            {
                var request = new AuthRequest
                {
                    Login = login,
                    Password = password,
                    MacAddress = _macAddress,
                    AppVersion = _appVersion
                };

                var json = JsonSerializer.Serialize(request);
                var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");

                var response = await _httpClient.PostAsync(ApiEndpoint, content);
                if (response.IsSuccessStatusCode)
                {
                    var responseJson = await response.Content.ReadAsStringAsync();
                    var authResponse = JsonSerializer.Deserialize<AuthResponse>(responseJson);
                    if (authResponse != null && authResponse.Success)
                    {
                        // Успешная авторизация, токен можно сохранить при необходимости
                        return true;
                    }
                }
                return false;
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка соединения: {ex.Message}", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return false;
            }
        }

        // Обработчик кнопки "Войти"
        private async void BtnLogin_Click(object sender, EventArgs e)
        {
            string login = txtLogin.Text.Trim();
            string password = txtPassword.Text;

            if (string.IsNullOrEmpty(login) || string.IsNullOrEmpty(password))
            {
                MessageBox.Show("Введите логин и пароль", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            btnLogin.Enabled = false;
            bool success = await Authenticate(login, password);
            btnLogin.Enabled = true;

            if (success)
            {
                _login = login;
                _password = password;
                ShowMainInterface();
                _accessTimer.Start(); // Запускаем периодическую проверку
            }
            else
            {
                MessageBox.Show("Неверный логин или пароль", "Ошибка авторизации", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        // Периодическая проверка доступа (каждые 20 секунд)
        private async void AccessTimer_Tick(object sender, EventArgs e)
        {
            // Отключаем таймер на время проверки, чтобы избежать множественных вызовов
            _accessTimer.Stop();

            bool accessGranted = await Authenticate(_login, _password);

            if (accessGranted)
            {
                // Доступ подтверждён – перезапускаем таймер
                _accessTimer.Start();
            }
            else
            {
                // Доступ запрещён – блокируем приложение
                _accessTimer.Stop();
                MessageBox.Show("Доступ к приложению утерян. Приложение будет закрыто.", "Доступ запрещён",
                    MessageBoxButtons.OK, MessageBoxIcon.Stop);
                Application.Exit();
            }
        }

        // Освобождение ресурсов при закрытии
        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            _httpClient?.Dispose();
            base.OnFormClosing(e);
        }
    }
}
