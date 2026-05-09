using System;
using System.Drawing;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace WindowsFormsClient
{
    // Точка входа
    static class Program
    {
        [STAThread]
        static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new FormAuth());
        }
    }

    // API клиент
    public static class ApiClient
    {
        private static readonly HttpClient _httpClient = new HttpClient
        {
            BaseAddress = new Uri("http://localhost:8000")
        };

        public static string Token { get; set; }

        public static async Task<(bool Success, string Token, string Error)> RegisterAsync(string username, string password, string clientVersion)
        {
            var data = new { username, password, client_version = clientVersion };
            return await PostAsync("/auth/register", data);
        }

        public static async Task<(bool Success, string Token, string Error)> LoginAsync(string username, string password, string clientVersion)
        {
            var data = new { username, password, client_version = clientVersion };
            return await PostAsync("/auth/login", data);
        }

        public static async Task<(bool Success, string Message, string Error)> RegisterDeviceAsync(string macAddress)
        {
            var data = new { mac_address = macAddress };
            return await PostWithTokenAsync("/auth/register-device", data);
        }

        public static async Task<(bool Success, string Message, string Error)> CheckLicenseAsync(string macAddress, string clientVersion)
        {
            var data = new { mac_address = macAddress, client_version = clientVersion };
            return await PostWithTokenAsync("/auth/check-license", data);
        }

        private static async Task<(bool Success, string Token, string Error)> PostAsync(string endpoint, object data)
        {
            try
            {
                var json = JsonSerializer.Serialize(data);
                var content = new StringContent(json, Encoding.UTF8, "application/json");
                var response = await _httpClient.PostAsync(endpoint, content);
                var responseString = await response.Content.ReadAsStringAsync();

                if (response.IsSuccessStatusCode)
                {
                    // Пытаемся извлечь токен из ответа (поддерживаем различные форматы)
                    string token = ExtractTokenFromJson(responseString);
                    if (token != null)
                        return (true, token, null);
                    else
                        return (false, null, "Токен не найден в ответе сервера.");
                }
                else
                {
                    var error = JsonSerializer.Deserialize<ErrorResponse>(responseString);
                    return (false, null, error?.detail ?? "Ошибка сервера");
                }
            }
            catch (Exception ex)
            {
                return (false, null, ex.Message);
            }
        }

        private static string ExtractTokenFromJson(string json)
        {
            try
            {
                // Используем классический блок using вместо using var (C# 8.0)
                using (JsonDocument doc = JsonDocument.Parse(json))
                {
                    // Ищем токен в полях: token, access_token, или в data.token
                    if (doc.RootElement.TryGetProperty("token", out var tokenElem))
                        return tokenElem.GetString();
                    if (doc.RootElement.TryGetProperty("access_token", out var accessTokenElem))
                        return accessTokenElem.GetString();
                    if (doc.RootElement.TryGetProperty("data", out var dataElem) && dataElem.TryGetProperty("token", out var nestedTokenElem))
                        return nestedTokenElem.GetString();
                    if (doc.RootElement.TryGetProperty("data", out dataElem) && dataElem.TryGetProperty("access_token", out var nestedAccessTokenElem))
                        return nestedAccessTokenElem.GetString();
                    return null;
                }
            }
            catch
            {
                return null;
            }
        }

        private static async Task<(bool Success, string Message, string Error)> PostWithTokenAsync(string endpoint, object data)
        {
            if (string.IsNullOrEmpty(Token))
                return (false, null, "Токен отсутствует. Выполните вход.");

            try
            {
                var json = JsonSerializer.Serialize(data);
                var content = new StringContent(json, Encoding.UTF8, "application/json");
                _httpClient.DefaultRequestHeaders.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", Token);
                var response = await _httpClient.PostAsync(endpoint, content);
                var responseString = await response.Content.ReadAsStringAsync();

                if (response.IsSuccessStatusCode)
                {
                    var result = JsonSerializer.Deserialize<SuccessResponse>(responseString);
                    return (true, result?.message ?? "Успешно", null);
                }
                else
                {
                    var error = JsonSerializer.Deserialize<ErrorResponse>(responseString);
                    return (false, null, error?.detail ?? "Ошибка сервера");
                }
            }
            catch (Exception ex)
            {
                return (false, null, ex.Message);
            }
        }

        // Вспомогательные классы для десериализации
        private class ErrorResponse
        {
            public string detail { get; set; }
        }

        private class SuccessResponse
        {
            public string message { get; set; }
        }
    }

    // Форма авторизации / регистрации
    public partial class FormAuth : Form
    {
        private TextBox txtUsername;
        private TextBox txtPassword;
        private TextBox txtClientVersion;
        private Button btnLogin;
        private Button btnRegister;
        private Label lblStatus;

        public FormAuth()
        {
            InitializeComponent();
            txtClientVersion.Text = "1.0.0";
        }

        private void InitializeComponent()
        {
            this.txtUsername = new TextBox();
            this.txtPassword = new TextBox();
            this.txtClientVersion = new TextBox();
            this.btnLogin = new Button();
            this.btnRegister = new Button();
            this.lblStatus = new Label();
            this.SuspendLayout();

            // txtUsername
            this.txtUsername.Location = new Point(12, 12);
            this.txtUsername.Size = new Size(260, 20);

            // txtPassword
            this.txtPassword.Location = new Point(12, 38);
            this.txtPassword.Size = new Size(260, 20);
            this.txtPassword.PasswordChar = '*';

            // txtClientVersion
            this.txtClientVersion.Location = new Point(12, 64);
            this.txtClientVersion.Size = new Size(260, 20);

            // btnLogin
            this.btnLogin.Location = new Point(12, 90);
            this.btnLogin.Size = new Size(125, 30);
            this.btnLogin.Text = "Войти";
            this.btnLogin.Click += new EventHandler(this.btnLogin_Click);

            // btnRegister
            this.btnRegister.Location = new Point(147, 90);
            this.btnRegister.Size = new Size(125, 30);
            this.btnRegister.Text = "Регистрация";
            this.btnRegister.Click += new EventHandler(this.btnRegister_Click);

            // lblStatus
            this.lblStatus.AutoSize = true;
            this.lblStatus.Location = new Point(12, 130);
            this.lblStatus.Size = new Size(0, 13);

            // FormAuth
            this.ClientSize = new Size(284, 161);
            this.Controls.Add(this.lblStatus);
            this.Controls.Add(this.btnRegister);
            this.Controls.Add(this.btnLogin);
            this.Controls.Add(this.txtClientVersion);
            this.Controls.Add(this.txtPassword);
            this.Controls.Add(this.txtUsername);
            this.Text = "Авторизация / Регистрация";
            this.ResumeLayout(false);
            this.PerformLayout();
        }

        private async void btnLogin_Click(object sender, EventArgs e)
        {
            string username = txtUsername.Text.Trim();
            string password = txtPassword.Text;
            string version = txtClientVersion.Text.Trim();

            if (string.IsNullOrEmpty(username) || string.IsNullOrEmpty(password))
            {
                lblStatus.Text = "Введите имя пользователя и пароль.";
                return;
            }

            lblStatus.Text = "Выполняется вход...";
            btnLogin.Enabled = false;
            btnRegister.Enabled = false;

            var (success, token, error) = await ApiClient.LoginAsync(username, password, version);
            if (success)
            {
                ApiClient.Token = token;
                lblStatus.Text = "Вход выполнен успешно!";
                FormMenu menu = new FormMenu();
                menu.Show();
                this.Hide();
            }
            else
            {
                lblStatus.Text = $"Ошибка: {error}";
                btnLogin.Enabled = true;
                btnRegister.Enabled = true;
            }
        }

        private async void btnRegister_Click(object sender, EventArgs e)
        {
            string username = txtUsername.Text.Trim();
            string password = txtPassword.Text;
            string version = txtClientVersion.Text.Trim();

            if (string.IsNullOrEmpty(username) || string.IsNullOrEmpty(password))
            {
                lblStatus.Text = "Введите имя пользователя и пароль.";
                return;
            }

            lblStatus.Text = "Выполняется регистрация...";
            btnLogin.Enabled = false;
            btnRegister.Enabled = false;

            var (success, token, error) = await ApiClient.RegisterAsync(username, password, version);
            if (success)
            {
                // Если регистрация вернула токен, используем его
                if (!string.IsNullOrEmpty(token))
                {
                    ApiClient.Token = token;
                    lblStatus.Text = "Регистрация успешна! Вход выполнен.";
                    FormMenu menu = new FormMenu();
                    menu.Show();
                    this.Hide();
                }
                else
                {
                    // Если токен не вернулся, пробуем войти автоматически
                    lblStatus.Text = "Регистрация успешна, выполняется автоматический вход...";
                    var (loginSuccess, loginToken, loginError) = await ApiClient.LoginAsync(username, password, version);
                    if (loginSuccess)
                    {
                        ApiClient.Token = loginToken;
                        lblStatus.Text = "Автоматический вход выполнен.";
                        FormMenu menu = new FormMenu();
                        menu.Show();
                        this.Hide();
                    }
                    else
                    {
                        lblStatus.Text = $"Регистрация успешна, но не удалось войти: {loginError}";
                        btnLogin.Enabled = true;
                        btnRegister.Enabled = true;
                    }
                }
            }
            else
            {
                lblStatus.Text = $"Ошибка: {error}";
                btnLogin.Enabled = true;
                btnRegister.Enabled = true;
            }
        }
    }

    // Меню после входа
    public partial class FormMenu : Form
    {
        private Button btnRegisterDevice;
        private Button btnCheckLicense;
        private Label lblInfo;

        public FormMenu()
        {
            InitializeComponent();
        }

        private void InitializeComponent()
        {
            this.btnRegisterDevice = new Button();
            this.btnCheckLicense = new Button();
            this.lblInfo = new Label();
            this.SuspendLayout();

            this.btnRegisterDevice.Location = new Point(12, 12);
            this.btnRegisterDevice.Size = new Size(260, 30);
            this.btnRegisterDevice.Text = "Зарегистрировать устройство";
            this.btnRegisterDevice.Click += new EventHandler(this.btnRegisterDevice_Click);

            this.btnCheckLicense.Location = new Point(12, 48);
            this.btnCheckLicense.Size = new Size(260, 30);
            this.btnCheckLicense.Text = "Проверить лицензию";
            this.btnCheckLicense.Click += new EventHandler(this.btnCheckLicense_Click);

            this.lblInfo.AutoSize = true;
            this.lblInfo.Location = new Point(12, 90);
            this.lblInfo.Size = new Size(0, 13);

            this.ClientSize = new Size(284, 111);
            this.Controls.Add(this.lblInfo);
            this.Controls.Add(this.btnCheckLicense);
            this.Controls.Add(this.btnRegisterDevice);
            this.Text = "Меню";
            this.ResumeLayout(false);
            this.PerformLayout();
        }

        private async void btnRegisterDevice_Click(object sender, EventArgs e)
        {
            string macAddress = InputDialog.Show("Введите MAC-адрес устройства:", "Регистрация устройства", "CC:CC:FF:FF:AA:BB");
            if (string.IsNullOrEmpty(macAddress)) return;

            btnRegisterDevice.Enabled = false;
            lblInfo.Text = "Регистрация устройства...";

            var (success, message, error) = await ApiClient.RegisterDeviceAsync(macAddress);
            if (success)
            {
                lblInfo.Text = $"Успешно: {message}";
                MessageBox.Show($"Устройство зарегистрировано.\n{message}", "Успех", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            else
            {
                lblInfo.Text = $"Ошибка: {error}";
                MessageBox.Show($"Ошибка: {error}", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            btnRegisterDevice.Enabled = true;
        }

        private async void btnCheckLicense_Click(object sender, EventArgs e)
        {
            string macAddress = InputDialog.Show("Введите MAC-адрес устройства:", "Проверка лицензии", "CC:CC:FF:FF:AA:BB");
            if (string.IsNullOrEmpty(macAddress)) return;

            string clientVersion = InputDialog.Show("Введите версию клиента:", "Проверка лицензии", "1.0.0");
            if (string.IsNullOrEmpty(clientVersion)) return;

            btnCheckLicense.Enabled = false;
            lblInfo.Text = "Проверка лицензии...";

            var (success, message, error) = await ApiClient.CheckLicenseAsync(macAddress, clientVersion);
            if (success)
            {
                lblInfo.Text = $"Успешно: {message}";
                MessageBox.Show($"Лицензия действительна.\n{message}", "Успех", MessageBoxButtons.OK, MessageBoxIcon.Information);

                FormApp app = new FormApp();
                app.Show();
                this.Close();
            }
            else
            {
                lblInfo.Text = $"Ошибка: {error}";
                MessageBox.Show($"Ошибка: {error}", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            btnCheckLicense.Enabled = true;
        }
    }

    // Простой диалог для ввода строки
    public static class InputDialog
    {
        public static string Show(string prompt, string title, string defaultValue = "")
        {
            Form form = new Form();
            Label label = new Label();
            TextBox textBox = new TextBox();
            Button buttonOk = new Button();
            Button buttonCancel = new Button();

            form.Text = title;
            label.Text = prompt;
            textBox.Text = defaultValue;

            buttonOk.Text = "OK";
            buttonCancel.Text = "Cancel";
            buttonOk.DialogResult = DialogResult.OK;
            buttonCancel.DialogResult = DialogResult.Cancel;

            label.SetBounds(9, 20, 372, 13);
            textBox.SetBounds(12, 36, 372, 20);
            buttonOk.SetBounds(228, 72, 75, 23);
            buttonCancel.SetBounds(309, 72, 75, 23);

            label.AutoSize = true;
            textBox.Anchor = textBox.Anchor | AnchorStyles.Right;
            buttonOk.Anchor = AnchorStyles.Bottom | AnchorStyles.Right;
            buttonCancel.Anchor = AnchorStyles.Bottom | AnchorStyles.Right;

            form.ClientSize = new Size(396, 107);
            form.Controls.AddRange(new Control[] { label, textBox, buttonOk, buttonCancel });
            form.ClientSize = new Size(Math.Max(300, label.Right + 10), form.ClientSize.Height);
            form.FormBorderStyle = FormBorderStyle.FixedDialog;
            form.StartPosition = FormStartPosition.CenterScreen;
            form.MinimizeBox = false;
            form.MaximizeBox = false;
            form.AcceptButton = buttonOk;
            form.CancelButton = buttonCancel;

            return form.ShowDialog() == DialogResult.OK ? textBox.Text : null;
        }
    }

    // Основное приложение с таймером на 10 секунд
    public partial class FormApp : Form
    {
        private System.Windows.Forms.Timer timer;
        private Label lblMessage;
        private int timeLeft = 10;

        public FormApp()
        {
            InitializeComponent();
            timer = new System.Windows.Forms.Timer();
            timer.Interval = 1000;
            timer.Tick += Timer_Tick;
            timer.Start();
        }

        private void InitializeComponent()
        {
            this.lblMessage = new Label();
            this.SuspendLayout();

            this.lblMessage.AutoSize = true;
            this.lblMessage.Font = new Font("Microsoft Sans Serif", 12F, FontStyle.Regular, GraphicsUnit.Point);
            this.lblMessage.Location = new Point(12, 9);
            this.lblMessage.Text = "Вы в приложении. Осталось секунд: 10";

            this.ClientSize = new Size(284, 61);
            this.Controls.Add(this.lblMessage);
            this.Text = "Приложение";
            this.ResumeLayout(false);
            this.PerformLayout();
        }

        private void Timer_Tick(object sender, EventArgs e)
        {
            timeLeft--;
            lblMessage.Text = $"Вы в приложении. Осталось секунд: {timeLeft}";
            if (timeLeft <= 0)
            {
                timer.Stop();
                MessageBox.Show("Время работы приложения истекло. Вы будете перенаправлены на форму авторизации.", "Выход", MessageBoxButtons.OK, MessageBoxIcon.Information);
                this.Close();
                FormAuth auth = new FormAuth();
                auth.Show();
            }
        }
    }
}